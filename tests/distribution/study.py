"""Read-only, paired Linux CLI study. Protocol: docs/evidence/T014_STUDY.md."""
import argparse
import asyncio
from collections import defaultdict
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import random
import shutil
import statistics as st
import subprocess
import tempfile

from benchmark import EPOCH, MODES, PIN, fixture, measure

ROOT = Path(__file__).resolve().parents[2]
SIZES = {"small-flat": 8, "medium-flat": 64, "monorepo": 256}
MODES_USED = ("discovery", "full")
STATES = ("first-touch", "warm-repeat")
SEED = 20261231
PAIRS = 20
BOOT = 5000


def schedule(seed=SEED, pairs=PAIRS):
    if pairs < 4 or pairs % 2:
        raise ValueError("each stratum requires an even number of pairs >= 4")
    rng = random.Random(seed)
    strata = [(shape, mode) for shape in SIZES for mode in MODES_USED]
    orders = {}
    for stratum in strata:
        orders[stratum] = [("slay", "npkill"), ("npkill", "slay")] * (pairs // 2)
        rng.shuffle(orders[stratum])
    for pair in range(pairs):
        block = list(strata)
        rng.shuffle(block)
        for shape, mode in block:
            yield shape, mode, pair, orders[shape, mode][pair]


def make_tree(root, shape, mode):
    if shape != "monorepo":
        return fixture(root, SIZES[shape], mode)
    expected = {}
    for i in range(SIZES[shape]):
        project = root / f"team-{i % 16:02}" / "packages" / f"app-{i:04}"
        target = project / "node_modules"
        target.mkdir(parents=True)
        marker = project / "package.json"
        marker.write_bytes(b"{}")
        os.utime(marker, (EPOCH+i, EPOCH+i))
        # Decoys deepen discovery without adding candidates. All timestamp-bearing
        # project files outside node_modules are fixed, including the real marker.
        (project / "src" / "empty").mkdir(parents=True)
        total = 0
        for k in range(8):
            payload = target / f"item-{k}"
            with payload.open("wb") as f:
                f.write(b"x" * (1+(i+k) % 32768))
                if (i+k) % 4 == 0:
                    f.seek(16384)
                    f.write(b"x")
            total += payload.stat().st_blocks * 512
        expected[target.relative_to(root).as_posix()] = {
            "size": total if mode == "full" else None,
            "projectModificationTime": (EPOCH+i)*1000 if mode == "full" else None,
            "riskAnalysis": {"isSensitive": False}}
    return expected


def q(values, frac):
    """Linear sample quantile, endpoints included."""
    s = sorted(values)
    x = (len(s)-1)*frac
    lo = math.floor(x)
    return s[lo] + (s[math.ceil(x)]-s[lo])*(x-lo)


def stat(values):
    return {"median": st.median(values), "q1": q(values, .25), "q3": q(values, .75),
            "p95": q(values, .95), "n": len(values)}


def paired(values, seed, draws=BOOT):
    """Order-stratified bootstrap on whole pairs; do not split warm/first pairs."""
    by_order = defaultdict(list)
    for order, a, b in values:
        if min(a,b) <= 0:
            raise ValueError("positive completion times required")
        by_order[order].append((b-a,b/a))
    if len(by_order) != 2 or len({len(v) for v in by_order.values()}) != 1:
        raise ValueError("missing or unbalanced tool orders")
    original = [p for group in by_order.values() for p in group]
    rng = random.Random(seed)
    deltas, ratios = [], []
    for _ in range(draws):
        resample = [p for group in by_order.values() for p in rng.choices(group, k=len(group))]
        deltas.append(st.median(p[0] for p in resample))
        ratios.append(st.median(p[1] for p in resample))
    def effect(idx, boot):
        return {"median":st.median(p[idx] for p in original), "interval_95":[q(boot,.025),q(boot,.975)]}
    return {"npkill_minus_slay_ms":effect(0,deltas), "npkill_over_slay":effect(1,ratios)}


def command(*cmd, cwd=None):
    return subprocess.check_output(cmd, cwd=cwd, text=True).strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_git(path):
    if command("git","status","--porcelain","--untracked-files=no",cwd=path):
        raise ValueError("expected clean tracked source")
    return command("git","rev-parse","HEAD",cwd=path)


def write_json(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")


def execute(binary, ref, receipt_path, out):
    if platform.system() != "Linux" or not Path("/usr/bin/time").is_file():
        raise ValueError("Linux with GNU time is required")
    source = clean_git(ROOT)
    if clean_git(ref) != PIN:
        raise ValueError("unexpected npkill revision")
    receipt = json.loads(receipt_path.read_text())
    if receipt["source_commit"] != source or receipt["binary_sha256"] != sha(binary):
        raise ValueError("binary does not match the clean-install receipt for this checkout")
    ref_cli = ref / "lib" / "cli.js"
    node = shutil.which("node")
    if not node: raise ValueError("Node required")
    tools = {"slay":[binary], "npkill":[node,ref_cli]}
    out.mkdir(exist_ok=False)
    plan = list(schedule())
    raw, failures, equivalence = [], [], {}
    with tempfile.TemporaryDirectory(prefix="slay-read-only-study-") as tmp:
        base = Path(tmp).resolve()
        metadata = {
            "schema":1,"state":"started","source_commit":source,"source_tree":command("git","rev-parse","HEAD^{tree}",cwd=ROOT),
            "pr_head":os.getenv("STUDY_PR_HEAD"), "run_id":os.getenv("GITHUB_RUN_ID"), "run_attempt":os.getenv("GITHUB_RUN_ATTEMPT"),
            "binary_sha256":sha(binary),"binary_bytes":binary.stat().st_size,"install_receipt_sha256":sha(receipt_path),
            "reference_commit":PIN,"reference_lock_sha256":sha(ref/"package-lock.json"),"reference_cli_sha256":sha(ref_cli),
            "node":command(node,"--version"),"node_binary_sha256":sha(Path(node)),
            "blood":command("blood","--version"),"clang_on_path":command("clang","--version").splitlines()[0] if shutil.which("clang") else None,
            "build":"blood build --frozen --release","gnu_time":command("/usr/bin/time","--version").splitlines()[0],
            "python":platform.python_version(),"kernel":platform.release(),"platform":platform.machine(),
            "runner_os":os.getenv("ImageOS"),"runner_image":os.getenv("ImageVersion"),"affinity":sorted(os.sched_getaffinity(0)),
            "cpu":next((s.split(":",1)[1].strip() for s in Path("/proc/cpuinfo").read_text().splitlines() if s.startswith("model name")),None),
            "filesystem":command("stat","-f","-c","%T",base),"pairs_per_stratum":PAIRS,
            "seed":SEED,"bootstrap_draws":BOOT,"sizes":SIZES,"args":{m:["--json-stream","-t","node_modules",*MODES[m]] for m in MODES_USED},
            "plan":[[s,m,p,list(o)] for s,m,p,o in plan]}
        write_json(out/"environment.json",metadata)
        with (out/"trials.jsonl").open("x",encoding="utf-8",buffering=1) as log:
            for shape,mode,pair,order in plan:
                for tool in order:
                    # Cleanup is limited to the private tree generated here; there is no external fixture argument.
                    with tempfile.TemporaryDirectory(dir=base) as unit:
                        box = Path(unit)
                        home, root = box/"home",box/"scan"
                        home.mkdir()
                        expected = make_tree(root,shape,mode)
                        sentinel = box/"outside-marker"
                        sentinel.write_bytes(b"unchanged")
                        for state in STATES:
                            row={"shape":shape,"mode":mode,"pair":pair,"first_tool":order[0],"tool":tool,"state":state}
                            try:
                                values=asyncio.run(measure(tools[tool],root,home,expected,Path("/usr/bin/time"),box/"rss",metadata["args"][mode]))
                                if sentinel.read_bytes() != b"unchanged":
                                    raise ValueError("outside sentinel changed")
                                key=(shape,mode)
                                digest=values["normalized_sha256"]
                                if equivalence.setdefault(key,digest) != digest:
                                    raise ValueError("tool or trial disagrees on normalized outputs; no comparable timing")
                                row.update(values,ok=True)
                            except Exception as exc:
                                err=str(exc).replace(str(box),"<fixture>")
                                row.update(ok=False,error=type(exc).__name__+": "+err[:600])
                                failures.append(row)
                            raw.append(row)
                            log.write(json.dumps(row,allow_nan=False)+"\n")
                            # Retaining and marking every failure avoids silently selecting measured successes.
        if failures:
            write_json(out/"verdict.json",{"verdict":"INVALID","failures":len(failures),"completed":len(raw)})
            raise ValueError("one or more read-only comparisons failed; no comparison is published")
        summary=summarize(raw)
        write_json(out/"summary.json",summary)
        write_json(out/"verdict.json",{"verdict":"MATCHED","completed":len(raw),"checked_rows":sum(r["results"] for r in raw)})
        (out/"report.md").write_text(render(summary),encoding="utf-8")


def summarize(raw):
    result={}
    for idx,(s,m,state) in enumerate((s,m,t) for s in SIZES for m in MODES_USED for t in STATES):
        data=[r for r in raw if r["shape"]==s and r["mode"]==m and r["state"]==state]
        by_tool={tool:sorted([r for r in data if r["tool"]==tool],key=lambda r:r["pair"]) for tool in ("slay","npkill")}
        for rows in by_tool.values():
            if [r["pair"] for r in rows] != list(range(PAIRS)) or not all(r["ok"] for r in rows):
                raise ValueError("incomplete paired trials")
        ps=[]
        for a,b in zip(*by_tool.values()):
            if a["normalized_sha256"]!=b["normalized_sha256"] or a["first_tool"]!=b["first_tool"]:
                raise ValueError("unmatched paired evidence")
            ps.append((a["first_tool"],a["completion_ms"],b["completion_ms"]))
        result["/".join((s,m,state))]={
            **{t:{k:stat([r[k] for r in rows]) for k in ("completion_ms","first_ms","peak_rss_kib")} for t,rows in by_tool.items()},
            "paired":paired(ps,SEED+idx)}
    return result


def render(summary):
    lines=["# Slay and npkill: matched Linux CLI observations","",
           "Wall time is process start through exit; peak RSS is GNU time (not summed process-tree memory).",
           "Twenty matched pairs per row. Difference = npkill minus Slay; intervals are within-run paired bootstrap estimates.",
           "First-touch is **not** cleared OS/disk caches. This is not a general speed claim or release sign-off.","",
           "| Fixture / mode / state | Slay ms | npkill ms | Paired difference ms [95% interval] | Peak RSS KiB (Slay / npkill) |",
           "|---|---:|---:|---:|---:|"]
    for name,v in summary.items():
        a,b=v["slay"],v["npkill"]
        e=v["paired"]["npkill_minus_slay_ms"]
        lo,hi=e["interval_95"]
        lines.append(f"| {name} | {a['completion_ms']['median']:.2f} | {b['completion_ms']['median']:.2f} | {e['median']:.2f} [{lo:.2f}, {hi:.2f}] | {a['peak_rss_kib']['median']:.0f} / {b['peak_rss_kib']['median']:.0f} |")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("binary","reference","installed_receipt","new_output_directory"):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    execute(a.binary.resolve(strict=True),a.reference.resolve(strict=True),a.installed_receipt.resolve(strict=True),a.new_output_directory)

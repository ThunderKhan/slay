"""Linux-only, read-only end-user CLI benchmark. Refuse to time non-equivalent output."""
import argparse
import asyncio
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import signal
import statistics
import subprocess
import tempfile
import time

PIN = "ca908483869c51ccf81dcde05a717c165b053785"
MODES = {"full": [], "discovery": ["--no-stats"], "allocation": ["--no-age"]}
EPOCH = 1500000000


def fixture(path, n, mode):
    """Fresh, populated and sparse candidates; unique names, fixed timestamps."""
    expected = {}
    for i in range(n):
        project = path / f"app-{i:04}"
        target = project / "node_modules"
        target.mkdir(parents=True)
        marker = project/"package.json"
        marker.write_text("{}")
        os.utime(marker, (EPOCH+i, EPOCH+i))
        item = target/"item"
        with item.open("wb") as f:
            f.write(b"x" * (13 + i))
            if i % 4 == 0:
                f.seek(16384)
                f.write(b"x")
        expected[target.relative_to(path).as_posix()] = {
            "size": None if mode == "discovery" else item.stat().st_blocks * 512,
            "projectModificationTime": (EPOCH+i)*1000 if mode == "full" else None,
            "riskAnalysis": {"isSensitive": False}}
    return expected


async def measure(argv, root, home, expected, gnutime, memory_file, options):
    # Wrap BOTH CLIs in the same small native process for ru_maxrss in KiB;
    # a Python wrapper's own high-water RSS would distort short processes.
    env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home), XDG_CACHE_HOME=str(home),
               USERPROFILE=str(home), NO_COLOR="1", CI="1")
    start = time.perf_counter_ns()
    proc = await asyncio.create_subprocess_exec(gnutime, "-f", "%M", "-o", str(memory_file),
        *argv, *options, cwd=root, env=env, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE, start_new_session=True)
    try:
        async with asyncio.timeout(60):
            # Drain stderr concurrently so diagnostics cannot deadlock stdout.
            err_task = asyncio.create_task(proc.stderr.read())
            first = await proc.stdout.readline()
            first_ns = time.perf_counter_ns()
            output = first + await proc.stdout.read()
            err = await err_task
            rc = await proc.wait()
            end = time.perf_counter_ns()
    except BaseException:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        await proc.wait()
        raise
    if rc or err or not first:
        raise RuntimeError(f"CLI failed (exit={rc}, stderr={err[:200]!r}, first result={bool(first)})")
    rows = {}
    for line in output.splitlines():
        event = json.loads(line)
        if event.keys() != {"version","result"} or event["version"] != 1:
            raise ValueError("unexpected JSONL envelope")
        row = event["result"].copy()
        path = Path(row.pop("path")).relative_to(root).as_posix()
        if path in rows or expected.get(path) != row:
            raise ValueError(f"non-equivalent result at {path}: {row!r} != {expected.get(path)!r}")
        rows[path] = row
    if rows != expected:
        raise ValueError(f"missing results: expected {len(expected)}, got {len(rows)}")
    return {"first_ms":(first_ns-start)/1e6, "completion_ms":(end-start)/1e6,
            "peak_rss_kib":int(memory_file.read_text().strip()),
            "results":len(rows),"normalized_sha256":hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",", ":")).encode()).hexdigest()}


def main(args):
    if platform.system() != "Linux":
        raise SystemExit("Linux GNU time and st_blocks are required for this benchmark")
    gnutime = Path(args.gnu_time).resolve()
    if not gnutime.is_file():
        raise SystemExit("Set --gnu-time to GNU time's executable (not a shell builtin)")
    rev = subprocess.check_output(["git","-C",args.reference,"rev-parse","HEAD"],text=True).strip()
    if rev != PIN or subprocess.check_output(["git","-C",args.reference,"status","--porcelain","--untracked-files=no"]).strip():
        raise SystemExit("expected clean, pinned npkill source")
    source = Path(__file__).resolve().parents[2]
    source_rev = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip()
    if subprocess.check_output(["git", "-C", source, "status", "--porcelain", "--untracked-files=no"]).strip():
        raise SystemExit("expected clean, committed Slay source for release evidence")
    mode = args.mode
    options = ["--json-stream", "-t", "node_modules", *MODES[mode]]
    cmd = {"slay":[args.binary.resolve()],"npkill":["node",args.reference.resolve()/"lib/cli.js"]}
    records = []
    cpu = next((s.split(":",1)[1].strip() for s in Path("/proc/cpuinfo").read_text().splitlines()
                if s.startswith("model name")), "unknown")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        fs = subprocess.check_output(["stat","-f","-c","%T",base],text=True).strip()
        for pair in range(args.pairs):
            # Each process gets its own tree and identically prepared isolated config.
            order = ["slay","npkill"] if pair%2 == 0 else ["npkill","slay"]
            for tool in order:
                home = base / f"{pair}-{tool}-home"
                home.mkdir()
                tree = base / f"{pair}-{tool}"
                expected = fixture(tree,args.projects,mode)
                for state in ("first-touch","warm-repeat"):
                    data = asyncio.run(measure(cmd[tool],tree,home,expected,gnutime,base/"memory",options))
                    records.append({"pair":pair,"tool":tool,"state":state,**data})
    stats = {}
    for tool in cmd:
        for state in ("first-touch","warm-repeat"):
            group = [r for r in records if r["tool"] == tool and r["state"] == state]
            stats[f"{tool}/{state}"] = {k:{"median":statistics.median(r[k] for r in group),
                "p95":sorted(r[k] for r in group)[math.ceil(.95*len(group))-1]}
                for k in ("first_ms","completion_ms","peak_rss_kib")}
    data = {"slay_source_commit":source_rev,"reference_commit":PIN,"binary_sha256":hashlib.sha256(args.binary.read_bytes()).hexdigest(),
            "binary_bytes":args.binary.stat().st_size,"kernel":platform.release(),"arch":platform.machine(),
            "cpu":cpu,"logical_cpus":os.cpu_count(),"cpu_affinity":sorted(os.sched_getaffinity(0)),"filesystem":fs,
            "node":subprocess.check_output(["node","--version"],text=True).strip(),
            "options":options,"mode":mode,"projects":args.projects,"samples_per_group":args.pairs,
            "memory_note":"GNU time maximum resident memory in KiB; not simultaneous process-tree aggregate.",
            "cache_note":"First-touch means no prior scan of this tree, not flushed OS caches. Warm repeat is a new process on the same tree. No machine-wide eviction.",
            "raw":records,"summary":stats}
    with args.out.open("x",encoding="utf-8") as f:
        json.dump(data,f,indent=2)
        f.write("\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path)
    p.add_argument("reference",type=Path,help="built pinned npkill checkout")
    p.add_argument("out",type=Path)
    p.add_argument("--gnu-time",default="/usr/bin/time")
    p.add_argument("--mode", choices=MODES, default="full")
    p.add_argument("--pairs",type=int,default=8)
    p.add_argument("--projects",type=int,default=128)
    a = p.parse_args()
    if not (2 <= a.pairs <= 100 and 1 <= a.projects <= 2048):
        p.error("use 2–100 pairs and 1–2048 fixture projects")
    main(a)

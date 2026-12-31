"""Scoped, Linux-VM-only exploratory cold-filesystem benchmark; see T014_COLD_CACHE_335D463.md."""
import argparse
import asyncio
from contextlib import contextmanager
from collections import defaultdict
import ctypes
import hashlib
import mmap
import json
import os
from pathlib import Path
import platform
import random
import re
import shutil
import stat as file_stat
import subprocess
import tempfile
import time

from benchmark import MODES, PIN, measure
from study import ROOT, clean_git, make_tree, paired, stat, write_json

HEAD = "edith/slay-cold-cache-335d463"
BASE = "335d4637d204f5e6fd84daa37b6d8642df3b9b26"
FILES = {
    ".github/workflows/cold-cache-research.yml",
    "tests/distribution/cold_cache.py",
    "tests/distribution/test_cold_cache.py",
    "docs/evidence/T014_COLD_CACHE_335D463.md",
}
SHAPES = ("medium-flat", "monorepo")
RUN_MODES = ("discovery", "full")
SEED = 2026123103
PAIRS = 20
EXACT = {
    "binary_sha256":"7980b78cc68f168eb855487a13d560c43863278e1b619c45c94eb581d38fab61",
    "reference_cli_sha256":"32686347e751061eed80a720f7c2adb5353d8074e666a1e613514c75ccf8addc",
    "reference_lock_sha256":"8b6876325e379ab06d61247f2661ccb8161a5b0cd9271f44cd575dfb5b07dd7b",
    "node_binary_sha256":"a7ec1b37e6ff9d187e4198c5b6df9a4eb1c74dd31804fb3bac55cc4ceca1ac01",
}
WITNESS_SIZE = 256 * 1024
IMAGE_SIZE = 128 * 1024 * 1024


def run(*argv, elevated=False, cwd=None):
    program = ["sudo", "-n", *argv] if elevated else list(argv)
    return subprocess.check_output(program, cwd=cwd, text=True, timeout=90).strip()


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def eligible(environ, system, uid):
    required = {
        "GITHUB_ACTIONS":"true",
        "GITHUB_REPOSITORY":"ThunderKhan/slay",
        "GITHUB_EVENT_NAME":"push",
        "GITHUB_REF":"refs/heads/"+HEAD,
        "RUNNER_ENVIRONMENT":"github-hosted",
        "RUNNER_OS":"Linux",
    }
    return system == "Linux" and uid != 0 and all(environ.get(k)==v for k,v in required.items())


def guard():
    if not eligible(os.environ, platform.system(), os.getuid()):
        raise RuntimeError("only the dedicated first-party GitHub-hosted Linux research branch may mount fixtures")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    if not temp.is_dir() or temp in (Path("/"),Path.home(),ROOT) or temp.stat().st_uid != os.getuid():
        raise RuntimeError("expected isolated runner-owned temporary directory")
    for tool in ("losetup","mount","umount","findmnt","mke2fs","sudo","node"):
        if not shutil.which(tool):
            raise RuntimeError("unavailable runner capability: "+tool)
    return temp


def plan(pairs=PAIRS):
    if pairs % 2 or pairs < 4:
        raise ValueError("balanced pairs required")
    rng = random.Random(SEED)
    strata = [(shape,mode) for shape in SHAPES for mode in RUN_MODES]
    orders = {}
    for s in strata:
        orders[s] = [("slay","npkill"),("npkill","slay")] * (pairs//2)
        rng.shuffle(orders[s])
    for i in range(pairs):
        block = list(strata)
        rng.shuffle(block)
        for shape,mode in block:
            yield shape,mode,i,orders[shape,mode][i]


def assert_delta(a,b, *, reading_witness=False):
    # Kernel block-stat field 3: 512-byte sectors read; field 7: sectors written.
    if len(a)<11 or len(a)!=len(b) or min(a+b)<0 or a[2]>b[2] or a[6]!=b[6]:
        raise ValueError("counter reset, malformed stats, or unexpected volume write")
    if len(a)>=15 and a[13]!=b[13]:
        raise ValueError("unexpected discard on read-only volume")
    if a[8] or b[8]:
        raise ValueError("counter snapshots must be quiescent")
    sectors=b[2]-a[2]
    if reading_witness and not sectors:
        raise ValueError("witness read did not cause block I/O")
    return sectors


def cache_gate(cold,warm):
    return cold > 0 and 0 <= warm <= cold/4


def stats(loop):
    p=Path("/sys/block")/Path(loop).name/"stat"
    return [int(v) for v in p.read_text().split()]


def settled(loop):
    # Quiescence snapshots only; do not inspect mount contents or flush caches.
    until=time.monotonic()+10
    old=stats(loop)
    while time.monotonic()<until:
        time.sleep(.05)
        new=stats(loop)
        if not new[8] and new==old:
            return new
        old=new
    raise RuntimeError("loop I/O did not quiesce")


def resident_bytes(path):
    # Owner-only, read-only mmap and mincore. Do not dereference the mapping;
    # querying page residency must not fault the witness's payload into cache.
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        st=os.fstat(fd)
        if st.st_uid!=os.getuid() or not file_stat.S_ISREG(st.st_mode) or st.st_size<=0:
            raise RuntimeError("mincore witness must be a nonempty regular file owned by runner")
        lib=ctypes.CDLL(None,use_errno=True)
        lib.mmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_long]
        lib.mmap.restype=ctypes.c_void_p
        lib.mincore.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_ubyte)]
        lib.mincore.restype=ctypes.c_int
        lib.munmap.argtypes=[ctypes.c_void_p,ctypes.c_size_t]
        lib.munmap.restype=ctypes.c_int
        size=st.st_size
        page=os.sysconf("SC_PAGE_SIZE")
        vec=(ctypes.c_ubyte*((size+page-1)//page))()
        addr=lib.mmap(None,size,mmap.PROT_READ,mmap.MAP_PRIVATE,fd,0)
        if addr==ctypes.c_void_p(-1).value or addr is None:
            raise OSError(ctypes.get_errno(),"mmap witness failed")
        try:
            if lib.mincore(addr,size,vec):
                raise OSError(ctypes.get_errno(),"mincore witness failed")
            return sum(min(page,size-i*page) for i,v in enumerate(vec) if v&1)
        finally:
            if lib.munmap(addr,size):
                raise OSError(ctypes.get_errno(),"munmap witness failed")
    finally:
        os.close(fd)


class Volume:
    def __init__(self, sandbox, shape):
        self.image=sandbox/(shape+".img")
        self.mount=sandbox/(shape+"-mounted")
        self.mount.mkdir(mode=0o700)
        tree=sandbox/(shape+"-source")
        tree.mkdir(mode=0o755)
        self.expected=make_tree(tree/"scan",shape,"full")
        # Calibration is explicitly outside the timed subtree.
        (tree/"witness.data").write_bytes(b"x"*WITNESS_SIZE)
        with self.image.open("xb") as handle:
            handle.truncate(IMAGE_SIZE)
        # No sudo: mke2fs formats only this just-created regular file, never a device.
        run("mke2fs","-q","-F","-t","ext4","-b","4096","-m","0",
            "-E","lazy_itable_init=0,lazy_journal_init=0","-d",str(tree),str(self.image))
        with self.image.open("rb") as handle:
            os.fsync(handle.fileno())
        self.image.chmod(0o400)
        self.image_hash=digest(self.image)
        self.loop=None
        self.mounted=False

    def backing_matches(self):
        # Never detach or unmount an unidentified device.
        if self.loop is None: return False
        p=Path("/sys/block")/Path(self.loop).name/"loop"/"backing_file"
        return p.is_file() and p.read_text().strip()==str(self.image)

    @contextmanager
    def attach(self):
        if self.loop is not None or self.mounted:
            raise RuntimeError("previous attachment not fully cleaned up")
        if run("losetup","-j",str(self.image),elevated=True):
            raise RuntimeError("image already associated; refusal")
        # Only these four narrowly scoped root commands exist: attach, mount,
        # unmount, detach. The benchmark itself never runs as root.
        self.loop=run("losetup","--find","--show","--nooverlap","--read-only",
                      "--direct-io=on",str(self.image),elevated=True)
        if not re.fullmatch(r"/dev/loop[0-9]+",self.loop):
            raise RuntimeError("unexpected loop device; do not operate on it")
        try:
            if not self.backing_matches():
                raise RuntimeError("loop backing identity changed")
            sys=Path("/sys/block")/Path(self.loop).name
            if (sys/"ro").read_text().strip()!="1" or (sys/"loop"/"dio").read_text().strip()!="1":
                raise RuntimeError("required read-only direct-I/O attachment unavailable")
            mount_check=subprocess.run(["findmnt","--mountpoint",str(self.mount)],capture_output=True,text=True,timeout=10)
            if mount_check.returncode!=1:
                raise RuntimeError("mountpoint already present or unknown")
            if self.mount.is_symlink() or any(self.mount.iterdir()):
                raise RuntimeError("mountpoint must be the empty private directory")
            run("mount","--no-mtab","-t","ext4","-o","ro,noload,nodev,nosuid,noexec,noatime",
                self.loop,str(self.mount),elevated=True)
            self.mounted=True
            self.require_mount()
            yield self
        finally:
            self.detach()

    def require_mount(self):
        fields=run("findmnt","--mountpoint",str(self.mount),"-n","-o","SOURCE,FSTYPE,OPTIONS").split()
        if len(fields)!=3 or fields[:2]!=[self.loop,"ext4"] or not {"ro","nodev","nosuid","noexec","noatime"}.issubset(fields[2].split(",")) or not self.backing_matches():
            raise RuntimeError("unexpected mount or backing identity")

    def detach(self):
        if self.mounted:
            self.require_mount()
            run("umount","--no-mtab",str(self.mount),elevated=True) # no -l/-f
            self.mounted=False
        if self.loop is not None:
            if not self.backing_matches():
                raise RuntimeError("refusing detach of unidentified backing")
            run("losetup","--detach",self.loop,elevated=True)
            until=time.monotonic()+10
            while self.backing_matches() and time.monotonic()<until:
                time.sleep(.05)
            if self.backing_matches() or run("losetup","-j",str(self.image),elevated=True):
                raise RuntimeError("detachment incomplete; no additional trial")
            self.loop=None

    def calibration(self):
        witness=self.mount/"witness.data"
        def resident():
            return resident_bytes(witness)
        with self.attach():
            before=resident()
            a=settled(self.loop); data=witness.read_bytes(); b=settled(self.loop)
            after=resident()
            assert_delta(a,b,reading_witness=True)
            if data!=b"x"*WITNESS_SIZE or before!=0 or after!=WITNESS_SIZE:
                raise RuntimeError("file-page cache calibration failed")
            # Inspect allocation on the actual mounted image, before any timed
            # mount. Only hand-labeled project/candidate names are expected.
            root=self.mount/"scan"
            for relative,row in self.expected.items():
                candidate=root/relative
                items=list(candidate.iterdir())
                if len(items)!=(8 if len(self.expected)==256 else 1) or not all(p.is_file() and not p.is_symlink() for p in items):
                    raise RuntimeError("fixture shape changed during image creation")
                row["size"]=sum(p.stat().st_blocks*512 for p in items)
                marker=candidate.parent/"package.json"
                if marker.stat().st_mtime_ns//1_000_000!=row["projectModificationTime"]:
                    raise RuntimeError("fixture clock mismatch")
        with self.attach():
            after_detach_attach=resident()
            if after_detach_attach!=0:
                raise RuntimeError("witness data survived the unmount/reattach")
        return {"initial_resident_bytes":before,"warmed_resident_bytes":after,
                "after_reattach_resident_bytes":after_detach_attach,"witness_read_sectors":b[2]-a[2]}


def summary(rows):
    grouped=defaultdict(list)
    for r in rows:
        grouped[r["shape"],r["mode"],r["state"]].append(r)
    result={}
    for idx,((s,m,state),group) in enumerate(sorted(grouped.items())):
        by_tool={tool:sorted((r for r in group if r["tool"]==tool),key=lambda r:r["pair"]) for tool in ("slay","npkill")}
        if any(len(g)!=PAIRS or [r["pair"] for r in g]!=list(range(PAIRS)) for g in by_tool.values()):
            raise ValueError("incomplete paired results")
        result["/".join((s,m,state))]={
            **{t:{metric:stat([r[metric] for r in g]) for metric in ("completion_ms","first_ms","peak_rss_kib","loop_sectors_read")}
              for t,g in by_tool.items()},
            "paired":paired([(a["first_tool"],a["completion_ms"],b["completion_ms"]) for a,b in zip(*by_tool.values())],SEED+idx)
        }
    if len(result)!=len(SHAPES)*len(RUN_MODES)*2:
        raise ValueError("incomplete study")
    return result


def experiment(binary,ref,out,temp):
    source=clean_git(ROOT)
    if clean_git(ref)!=PIN: raise ValueError("reference mismatch")
    changed=set(run("git","diff","--name-only",BASE,source,cwd=ROOT).splitlines())
    if changed!=FILES: raise ValueError("unexpected source relative to exact core candidate")
    if not out.parent.samefile(temp) or out.exists(): raise ValueError("new result directory must be directly under runner temp")
    if not binary.is_relative_to(temp) or not ref.is_relative_to(temp):
        raise ValueError("build and reference must reside under runner temporary workspace")
    out.mkdir()
    sandbox=Path(tempfile.mkdtemp(prefix="slay-loop-fixtures-",dir=temp)).resolve()
    volumes={}
    raw=[]
    plan_rows=list(plan())
    try:
        meta={"schema":1,"state":"preregistered-research","source_commit":source,"core_source":BASE,
              "source_tree":run("git","rev-parse","HEAD^{tree}",cwd=ROOT),"reference_commit":PIN,
              "reference_cli_sha256":digest(ref/"lib"/"cli.js"),"reference_lock_sha256":digest(ref/"package-lock.json"),
              "binary_sha256":digest(binary),"binary_bytes":binary.stat().st_size,
              "runner_environment":os.getenv("RUNNER_ENVIRONMENT"),"run_id":os.getenv("GITHUB_RUN_ID"),
              "node":run("node","--version"),"node_binary_sha256":digest(Path(shutil.which("node"))),
              "blood":run("blood","--version"),"clang":run("clang","--version"),
              "kernel":platform.release(),"cpu":next((l.split(":",1)[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines() if l.startswith("model name")),None),
              "affinity":sorted(os.sched_getaffinity(0)),"seed":SEED,"pairs":PAIRS,"mount_options":"ro,noload,nodev,nosuid,noexec,noatime",
              "loop":"readonly verified direct I/O","source_change_paths":sorted(changed),
              "plan":[[s,m,p,list(o)] for s,m,p,o in plan_rows]}
        write_json(out/"environment.json",meta)
        if any(meta[k]!=v for k,v in EXACT.items()):
            raise ValueError("executable, Node runtime or pinned reference differs from exact integrated-run evidence")
        for s in SHAPES:
            volumes[s]=Volume(sandbox,s)
            calibration=volumes[s].calibration()
            write_json(out/(s+"-calibration.json"),{**calibration,"image_sha256":volumes[s].image_hash,"manifest":volumes[s].expected})
        for s,m,pair,order in plan_rows:
            v=volumes[s]
            oracle={p:(row if m=="full" else {"size":None,"projectModificationTime":None,"riskAnalysis":row["riskAnalysis"]}) for p,row in v.expected.items()}
            for t in order:
                home=Path(tempfile.mkdtemp(prefix="home-",dir=sandbox))
                argv=[binary] if t=="slay" else ["node",ref/"lib"/"cli.js"]
                args=["--json-stream","-t","node_modules",*MODES[m]]
                with v.attach():
                    sectors=[]
                    for state in ("mount-cold","warm-repeat"):
                        row={"shape":s,"mode":m,"pair":pair,"first_tool":order[0],"tool":t,"state":state}
                        try:
                            a=settled(v.loop)
                            values=asyncio.run(measure(argv,v.mount/"scan",home,oracle,Path("/usr/bin/time"),home/"rss",args))
                            b=settled(v.loop)
                            n=assert_delta(a,b)
                            row.update(values,loop_before=a,loop_after=b,loop_sectors_read=n,ok=True)
                            sectors.append(n)
                            if len(sectors)==2 and not cache_gate(*sectors):
                                raise RuntimeError("cold/warm read-sector criterion not met")
                        except Exception as err:
                            row.update(ok=False,error=str(err).replace(str(sandbox),"<fixture>")[:400])
                            raise
                        finally:
                            raw.append(row)
                            with (out/"trials.jsonl").open("a") as f:
                                print(json.dumps(row,allow_nan=False),file=f)
        for shape,v in volumes.items():
            if digest(v.image)!=v.image_hash:
                raise RuntimeError("fixture volume was mutated")
        # Match normalized output digests within every same-workload stratum.
        hashes=defaultdict(set)
        for row in raw:
            hashes[row["shape"],row["mode"]].add(row["normalized_sha256"])
        if len(raw)!=len(SHAPES)*len(RUN_MODES)*PAIRS*4 or any(len(h)!=1 for h in hashes.values()):
            raise RuntimeError("incomplete or non-equivalent results")
        s=summary(raw)
        write_json(out/"summary.json",s)
        write_json(out/"verdict.json",{"verdict":"CONTROLLED_MOUNT_COLD_OBSERVED","completed":len(raw),
                    "checked_rows":sum(r["results"] for r in raw),"image_hash_verified":True})
    except Exception as e:
        write_json(out/"verdict.json",{"verdict":"INVALID_OR_UNAVAILABLE","completed":len(raw),"error":str(e).replace(str(sandbox),"<fixture>")[:600]})
        raise
    finally:
        # No recursive cleanup if a mount is still attached or teardown ambiguous.
        if all(v.loop is None and not v.mounted for v in volumes.values()):
            shutil.rmtree(sandbox)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("binary","reference","new_output_directory"):
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    temp=guard() # MUST precede any elevated operation.
    experiment(a.binary.resolve(strict=True),a.reference.resolve(strict=True),a.new_output_directory.absolute(),temp)

"""Report native SDK/lease availability on a generated, no-mutation fixture."""
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile


def snapshot(base):
    result = {}
    for path in (base, *sorted(base.rglob("*"))):
        info = path.lstat()
        assert stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)
        digest = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        result[str(path.relative_to(base))] = (
            info.st_mode, info.st_uid, info.st_gid, info.st_dev, info.st_ino,
            info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns, digest,
        )
    # Access time is deliberately excluded: reading the sentinel may change it.
    return result


def main():
    if sys.platform != "darwin" or os.geteuid() == 0:
        raise SystemExit("requires real, unprivileged macOS")
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify.py PROBE")
    exe = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="slay-darwin-lease-", dir=os.getenv("RUNNER_TEMP")) as tmp:
        base = Path(tmp).resolve()
        candidate = base / "candidate"
        candidate.mkdir(mode=0o700)
        (candidate / "marker").write_bytes(b"lease-candidate-sentinel")
        (base / "outside").write_bytes(b"lease-outside-sentinel")
        fd = os.open(candidate, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            before = snapshot(base)
            info = os.fstat(fd)
            assert (info.st_dev, info.st_ino) == (candidate.stat().st_dev, candidate.stat().st_ino)
            run = subprocess.run([exe, str(fd)], cwd=base, pass_fds=(fd,),
                                 capture_output=True, text=True, timeout=10)
            print(run.stdout, end="")
            if run.stderr:
                print(run.stderr, end="", file=sys.stderr)
        finally:
            os.close(fd)
        assert snapshot(base) == before, "fixture identity, metadata, names or bytes changed"
        run.check_returncode()
        assert run.stdout.count("CLASSIFICATION:") == 1, run.stdout
    print("PASS: generated fixture and outside sentinel unchanged; no namespace operation attempted")


if __name__ == "__main__":
    main()

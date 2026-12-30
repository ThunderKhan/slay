"""Produce an interruption only in a fresh private fixture, then inspect it."""
import ctypes
import errno
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

STAGE = ".slay-0123456789abcdef0123456789abcdef"


def interrupt():
    # Called only with cwd set to the freshly created Python temp fixture.
    # No externally supplied paths are passed to the rename primitive.
    assert Path(".").resolve().name.startswith("slay-darwin-recovery-")
    assert set(os.listdir(".")) == {"workspace", "outside"}
    root = os.open("workspace", os.O_DIRECTORY | os.O_NOFOLLOW)
    os.mkdir(STAGE, mode=0o700, dir_fd=root)
    stage = os.open(STAGE, os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
    move = ctypes.CDLL(None, use_errno=True).renameatx_np
    move.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    move.restype = ctypes.c_int
    assert move(root, b"node_modules", stage, b"dir-0", 4) == 0
    item = os.open("dir-0", os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=stage)
    assert move(item, b"leaf", stage, b"pending", 4) == 0
    # An occupied staging name is never overwritten. Keep both fixture
    # objects and then end without performing any cleanup in the child.
    assert move(root, b"intact", stage, b"pending", 4) == -1
    assert ctypes.get_errno() == errno.EEXIST
    os._exit(77)


def main():
    if sys.platform != "darwin":
        raise SystemExit("requires real macOS")
    exe = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="slay-darwin-recovery-", dir=os.getenv("RUNNER_TEMP")) as tmp:
        base = Path(tmp).resolve()
        root = base / "workspace"
        outside = base / "outside"
        target = root / "node_modules"
        target.mkdir(parents=True)
        outside.mkdir()
        (outside / "marker").write_bytes(b"outside sentinel")
        (target / "leaf").write_bytes(b"original leaf")
        (target / "untouched").write_bytes(b"unmoved leaf")
        (target / "link").symlink_to(outside, target_is_directory=True)
        (root / "intact").write_bytes(b"collision survivor")
        child = subprocess.run([sys.executable, Path(__file__).resolve(), "--interrupt-fixture"],
                               cwd=base, capture_output=True, timeout=10)
        assert child.returncode == 77, child

        stage = root / STAGE
        target.mkdir()
        (target / "replacement").write_bytes(b"new target")

        def inspect(path, scope=root):
            run = subprocess.run([exe, "--inspect-stage", scope, path], cwd=base,
                                 capture_output=True, text=True, timeout=10, check=True)
            return json.loads(run.stdout)

        report = inspect(stage)
        assert report, report
        detail = report["stage"]
        assert detail["decision"] == "manual-inspection-only"
        assert detail["uid"] == os.geteuid()
        assert detail["mode"] == "0700"
        assert detail["acl"] in {"unavailable", "returned_unreviewed"}, detail
        assert detail["slots"] == [{"name": "dir-0", "kind": "directory"},
                                  {"name": "pending", "kind": "file"}], detail
        assert report["chain"][-1][1] == stage.stat().st_ino
        assert report == inspect(stage)
        print("ordinary stage ACL evidence:", detail["acl"])

        # Independently verify the interrupted namespace and preservation.
        assert (stage / "pending").read_bytes() == b"original leaf"
        assert (stage / "dir-0" / "untouched").read_bytes() == b"unmoved leaf"
        assert (stage / "dir-0" / "link").is_symlink()
        assert (root / "intact").read_bytes() == b"collision survivor"
        assert (target / "replacement").read_bytes() == b"new target"
        assert (outside / "marker").read_bytes() == b"outside sentinel"

        stage.chmod(0o755)
        assert inspect(stage) is None
        stage.chmod(0o700)
        subprocess.run(["/bin/chmod", "+a", "everyone allow list,search", stage], check=True, timeout=10)
        acl = inspect(stage)
        assert acl and acl["stage"]["acl"] == "returned_unreviewed", acl
        assert acl["stage"]["decision"] == "manual-inspection-only"
        subprocess.run(["/bin/chmod", "-N", stage], check=True, timeout=10)

        # A replaced stage's path is not evidence of identity; one symlink
        # slot is reported by no-follow metadata rather than traversed.
        saved = root / "original-stage"
        stage.rename(saved)
        stage.mkdir(mode=0o700)
        (stage / "pending").symlink_to(outside, target_is_directory=True)
        (stage / "odd name\n").write_bytes(b"unrecognized slot kept")
        changed = inspect(stage)
        assert changed["chain"][-1] != report["chain"][-1]
        assert changed["stage"]["slots"] == [{"name":"odd name\n","kind":"file"},
                                            {"name":"pending","kind":"symlink"}]
        linked = root / (".slay-" + "f"*32)
        linked.symlink_to(saved, target_is_directory=True)
        assert inspect(linked) is None
        assert inspect(saved) is None
        assert inspect(stage, outside) is None
        assert (saved / "pending").read_bytes() == b"original leaf"
        assert (outside / "marker").read_bytes() == b"outside sentinel"
        assert stat.S_ISLNK((stage / "pending").lstat().st_mode)
        assert (stage / "odd name\n").read_bytes() == b"unrecognized slot kept"
    print("PASS: interrupted no-overwrite fixture, exact owner/mode, ACL evidence, read-only recovery and sentinels")


if __name__ == "__main__":
    if sys.argv[1:] == ["--interrupt-fixture"]:
        interrupt()
    else:
        main()

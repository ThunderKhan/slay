"""Compare a read-only Blood observation with Darwin stat on private fixtures."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    if sys.platform != "darwin":
        raise SystemExit("requires real macOS (not a Linux simulation)")
    exe = Path(sys.argv[1]).resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="slay-darwin-id-", dir=os.getenv("RUNNER_TEMP")) as tmp:
        base = Path(tmp).resolve()
        root = base / "workspace"
        parent = root / "project 場所"
        target = parent / "node_modules"
        outside = base / "outside"
        target.mkdir(parents=True)
        outside.mkdir()
        keep = outside / "keep"
        keep.write_bytes(b"not in workspace")
        marker = target / "keep"
        marker.write_bytes(b"selected contents")

        def probe(anchor, path):
            result = subprocess.run([exe, anchor, path], cwd=base, capture_output=True,
                                    text=True, timeout=10, check=True)
            return json.loads(result.stdout)

        def verify_observation():
            snapshot = probe(root, target)
            assert isinstance(snapshot, dict), snapshot
            assert (snapshot["root"], snapshot["target"]) == (str(root), str(target))
            paths = [*reversed(target.parents), target]
            assert [e[1] for e in snapshot["chain"]] == [p.stat().st_ino for p in paths]
            unique = {tuple(e[:2]) for e in snapshot["chain"]}
            assert len(unique) == len(paths)
            assert len({e[0] for e in snapshot["chain"][paths.index(root):]}) == 1
            sec, nsec = map(int, snapshot["change"].split(":"))
            assert sec*10**9+nsec == target.stat().st_ctime_ns
            return snapshot

        first = verify_observation()
        assert verify_observation() == first
        (root / "unrelated").mkdir()
        assert verify_observation() == first, "unrelated sibling invalidated chain"
        (target / "new").touch()
        edited = verify_observation()
        assert edited["change"] != first["change"] and edited["chain"] == first["chain"]

        # Reuse the identical candidate directory in a replacement parent.
        # Existing target inode alone cannot detect this transition.
        saved = root / "original"
        parent.rename(saved)
        parent.mkdir()
        (saved / target.name).rename(target)
        replaced = verify_observation()
        assert replaced["chain"][-1] == first["chain"][-1]
        assert replaced["chain"][-2] != first["chain"][-2]

        # A fresh directory at the old target name must not compare equal.
        old = parent / "former"
        target.rename(old)
        target.mkdir()
        assert verify_observation()["chain"][-1] != first["chain"][-1]
        alias = root / "alias"
        alias.symlink_to(parent, target_is_directory=True)
        link = parent / "outside"
        link.symlink_to(outside, target_is_directory=True)
        for invalid in (alias / target.name, link, link / "keep", outside, keep,
                        root, root.parent, str(root)+"/../outside", str(root)+"//project",
                        str(target)+"/", "/", root / "missing"):
            assert probe(root, invalid) is None, invalid
        assert probe(alias, alias / target.name) is None
        assert probe("/", target) is None
        # Boundary read only, no directory enumeration or deletion; Data is
        # physically distinct from the system volume on our macOS 15 runner.
        assert probe("/System", "/System/Volumes/Data") is None
        assert (old / "keep").read_bytes() == b"selected contents"
        assert keep.read_bytes() == b"not in workspace"
        assert not list(base.rglob(".slay-*"))
    print("PASS: absolute attachment chain, stat oracle, scoped volume, replacements, links and no staging")


if __name__ == "__main__":
    main()

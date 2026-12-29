"""Rehearse a native install without touching PATH, home, or any real project."""
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import distribution as dist


def check(binary, toolchain):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        bundle = dist.pack(binary, root/"one", toolchain)
        second = dist.pack(binary, root/"two", toolchain)
        assert bundle.read_bytes() == second.read_bytes(), "bundle changed between identical builds"
        digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
        assert Path(str(bundle)+".sha256").read_text().strip() == f"{digest}  {bundle.name}"
        dest = root/"installed"

        def reject(archive, expected):
            try:
                dist.install(archive, expected, dest)
            except ValueError:
                pass
            else:
                raise AssertionError("invalid archive accepted")
            assert not dest.exists()

        reject(bundle, "0"*64)
        wrong = root/"another-platform.zip"
        wrong.write_bytes(bundle.read_bytes())
        reject(wrong, digest)
        bad = root/bundle.name
        with zipfile.ZipFile(io.BytesIO(bundle.read_bytes())) as src:
            files = {k:src.read(k) for k in src.namelist()}
        for changed in (dict(files, **{"../escape": b"reject"}), dict(files, **{dist.binary_name():b"wrong CPU"})):
            with zipfile.ZipFile(bad, "w") as z:
                for key, value in changed.items():
                    z.writestr(key, value)
            reject(bad, hashlib.sha256(bad.read_bytes()).hexdigest())
            assert not (root/"escape").exists()

        dist.install(bundle, digest, dest)
        sentinel = dest/"unrelated"
        sentinel.write_text("preserve")
        try:
            dist.install(bundle, digest, dest)
        except FileExistsError:
            pass
        else:
            raise AssertionError("installer replaced existing destination")

        exe = dest/dist.binary_name()
        assert subprocess.check_output([exe, "--version"], text=True, timeout=10).strip() == "v"+dist.VERSION
        home = root/"home"
        home.mkdir()
        scan = root/"fixture"
        artifact = scan/"sample"/"node_modules"
        artifact.mkdir(parents=True)
        marker = artifact/"marker"
        marker.write_text("not deleted")
        output = subprocess.check_output([exe, "--json", "--no-stats"], cwd=scan,
            env=dict(os.environ, HOME=str(home), USERPROFILE=str(home)), text=True, timeout=15)
        assert [Path(x["path"]).resolve() for x in json.loads(output)["results"]] == [artifact.resolve()]
        for member in files:
            (dest/member).unlink()
        assert list(dest.iterdir()) == [sentinel] and sentinel.read_text() == "preserve"
        assert marker.read_text() == "not deleted"


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
    print("PASS native distribution integrity, install, scan, and uninstall")

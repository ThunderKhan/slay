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
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP")) as tmp:
        root = Path(tmp)
        bundle = dist.pack(binary, root/"one", toolchain)
        second = dist.pack(binary, root/"two", toolchain)
        assert bundle.read_bytes() == second.read_bytes(), "bundle changed between identical builds"
        digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
        assert Path(str(bundle)+".sha256").read_text().strip() == f"{digest}  {bundle.name}"
        dest = root/"installed with spaces"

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
        changed_cpu = bytearray(files[dist.binary_name()])
        host = dist.target()
        if host == "linux-x86_64":
            changed_cpu[18:20] = b"\xb7\x00"  # AArch64
        elif host == "macos-arm64":
            changed_cpu[4:8] = b"\x07\x00\x00\x01"  # x86-64
        else:
            pe = int.from_bytes(changed_cpu[60:64], "little")
            changed_cpu[pe+4:pe+6] = b"\x64\xaa"  # ARM64
        for changed in (dict(files, **{"../escape": b"reject"}),
                        dict(files, **{dist.binary_name():bytes(changed_cpu)}),
                        dict(files, **{dist.binary_name():b"invalid executable"})):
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
        home = root/"home"
        home.mkdir()
        # The installed executable must not rely on the Blood toolchain or Node on PATH.
        env = dict(os.environ, PATH=os.defpath, HOME=str(home), USERPROFILE=str(home),
                   XDG_CONFIG_HOME=str(home))
        assert subprocess.check_output([exe, "--version"], env=env, encoding="utf-8", timeout=10).strip() == "v"+dist.VERSION
        scan = root/"fixture with spaces"
        artifact = scan/"sample"/"node_modules"
        artifact.mkdir(parents=True)
        marker = artifact/"marker"
        marker.write_text("not deleted")
        output = subprocess.check_output([exe, "--json", "--no-stats", "--include-sensitive", "-t", "node_modules"], cwd=scan,
            env=env, encoding="utf-8", timeout=15)
        assert [Path(x["path"]).resolve() for x in json.loads(output)["results"]] == [artifact.resolve()]
        if dist.target() != "linux-x86_64":
            # Unsupported native removal must still refuse safely after install.
            for extra in (["--dry-run"], []):
                result = subprocess.run([exe, "--json", "--no-stats", "--include-sensitive", "-t", "node_modules", "-D", "-y", *extra],
                    cwd=scan, env=env, capture_output=True, encoding="utf-8", timeout=15)
                rows = json.loads(result.stdout)["results"]
                assert result.returncode != 0 and len(rows) == 1, result
                assert rows[0]["deletion"]["success"] is False and rows[0]["deletion"]["error"], rows
                assert marker.read_text() == "not deleted"
        # Exercise the native console using the verified, extracted release
        # executable (not the debug build or a source-tree executable). This
        # remains an isolated CI rehearsal, never installs on a user machine.
        if dist.target() == "windows-x86_64":
            subprocess.run([sys.executable, ROOT / "tests/terminal/windows_console.py", exe],
                           check=True, timeout=360)
        print(f"Verified release archive {bundle.name} SHA256 {digest}")
        for member in files:
            (dest/member).unlink()
        assert list(dest.iterdir()) == [sentinel] and sentinel.read_text() == "preserve"
        assert marker.read_text() == "not deleted"


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
    print("PASS native distribution integrity, install, scan, and uninstall")

"""Rehearse a native install without touching PATH, home, or any real project."""
import argparse
import faulthandler
import hashlib
import io
import json
import os
import signal
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import distribution as dist
from installed_product import POLICIES, validate_policy, verify as verify_installed_product
from native_installer import verify as verify_native_installer


def check(binary, toolchain, policy, evidence_file=None):
    validate_policy(policy)
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP")) as tmp:
        root = Path(tmp)
        bundle = dist.pack(binary, root/"one", toolchain)
        second = dist.pack(binary, root/"two", toolchain)
        assert bundle.read_bytes() == second.read_bytes(), "bundle changed between identical builds"
        digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
        assert Path(str(bundle)+".sha256").read_text().strip() == f"{digest}  {bundle.name}"
        home = root/"home with spaces"
        home.mkdir()
        # Exercise the exact one-command default install in an isolated user home.
        env = dict(os.environ, PATH=os.defpath, HOME=str(home), USERPROFILE=str(home),
                   XDG_CONFIG_HOME=str(home), NO_COLOR="1", PYTHONDONTWRITEBYTECODE="1")
        dest = home/f"slay-{dist.VERSION}-{dist.target()}"
        installer = ROOT/"tools/distribution.py"

        def installer_cli(*args, success=True):
            result = subprocess.run([sys.executable, installer, *args], cwd=root, env=env,
                                    capture_output=True, encoding="utf-8", timeout=30)
            assert (result.returncode == 0) == success, result
            return result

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

        # A valid digest does not excuse a corrupt ZIP or a disguised link.
        bad.write_bytes(b"not a ZIP archive")
        installer_cli("install",bad,dist.sha(bad.read_bytes()),success=False)
        assert not dest.exists()
        with zipfile.ZipFile(bad,"w") as z:
            for key,value in files.items():
                info=zipfile.ZipInfo(key)
                info.create_system=3
                info.external_attr=((stat.S_IFLNK|0o777) if key=="LICENSE" else (stat.S_IFREG|0o644))<<16
                z.writestr(info,value)
        reject(bad,dist.sha(bad.read_bytes()))

        result = installer_cli("install", bundle, digest)
        assert "Installed:" in result.stdout and dest.is_dir(), result
        exe = dest/dist.binary_name()
        assert exe.exists() and dist.sha(exe.read_bytes()) == dist.sha(binary.read_bytes())
        assert all((dest/name).read_bytes()==contents for name,contents in files.items())
        sentinel = dest/"unrelated"
        sentinel.write_text("preserve")
        installer_cli("install", bundle, digest, success=False)
        assert sentinel.read_text() == "preserve"

        assert subprocess.check_output([exe, "--version"], env=env, encoding="utf-8", timeout=10).strip() == "v"+dist.VERSION
        # Test exact end-user operation through the OS-native installer.
        # The internal Python pack/install remains useful independent tooling.
        def installed_cli(native_exe,native_env):
            print("Checking installed CLI interactions", flush=True)
            evidence=verify_installed_product(native_exe,root/"installed CLI fixtures",policy,native_env)
            subprocess.run([sys.executable,ROOT/"tests/integration/exclude_trailing.py",native_exe],
                            cwd=root,check=True,timeout=180,env=native_env)
            evidence["T004.trailing_separators"]="passed hand-labeled aggregate and stream fixtures twice"
            if dist.target()=="windows-x86_64":
                subprocess.run([sys.executable,ROOT/"tests/terminal/windows_console.py",native_exe,
                                "--removal-policy",policy],check=True,timeout=480,env=native_env)
            else:
                from installed_pty import verify as verify_pty
                print("Checking installed binary in its private PTY", flush=True)
                # Terminal ioctls and fork are outside subprocess.run timeouts.
                if sys.platform == "darwin":
                    signal.alarm(60)
                verify_pty(native_exe,root/"native tty",policy,native_env)
                if sys.platform == "darwin":
                    signal.alarm(180)
            return evidence,"verified"
        print("Checking native installer in a temporary home", flush=True)
        evidence,console=verify_native_installer(bundle,digest,root/"native installer",env,
                                                  dist.target(),dist.VERSION,dist.binary_name(),installed_cli)

        # A modified installed member must block the entire uninstall before
        # any other owned file is removed. Restore only our fixture afterward.
        usage=dest/"USAGE.md"
        original=usage.read_bytes()
        usage.write_bytes(original+b"\nchanged fixture")
        installer_cli("uninstall",success=False)
        assert exe.is_file() and sentinel.read_text()=="preserve" and usage.read_bytes()!=original
        usage.write_bytes(original)
        # Refuse an unrelated directory, even when it carries a familiar name.
        foreign=root/"unrelated directory";foreign.mkdir()
        unrelated=foreign/dist.binary_name();unrelated.write_bytes(b"preserve this file")
        installer_cli("uninstall",foreign,success=False)
        assert unrelated.read_bytes()==b"preserve this file"
        # A copied authentic install record cannot authorize another directory.
        (foreign/dist.INSTALL_RECORD).write_bytes((dest/dist.INSTALL_RECORD).read_bytes())
        installer_cli("uninstall",foreign,success=False)
        assert unrelated.read_bytes()==b"preserve this file" and (foreign/dist.INSTALL_RECORD).is_file()
        installer_cli("uninstall")
        assert list(dest.iterdir())==[sentinel] and sentinel.read_text()=="preserve"
        print(f"Verified release archive {bundle.name} SHA256 {digest}")
        report={"source_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                "source_tree":subprocess.check_output(["git","rev-parse","HEAD^{tree}"],cwd=ROOT,text=True).strip(),
                "platform":dist.target(),"archive":bundle.name,"archive_sha256":digest,
                "binary_sha256":dist.sha(binary.read_bytes()),"removal_policy":policy,
                "installed_product":evidence,"native_console":console,
                "checksum_and_architecture":"verified","one_command_install":"verified",
                "one_command_uninstall":"verified","os_native_installer":"verified","unrelated_files":"preserved",
                "native_archive_rejections":["wrong platform filename","wrong version filename","alternate CPU field",
                                             "truncated matching header","unexpected member","duplicate member","path escape"],
                "other_version_record":"synthetic sibling record refused and preserved",
                "partial_install":"missing-record fixture refused and preserved",
                "partial_uninstall_retry":"verified from first-member-missing fixture"}
        if evidence_file is not None:
            with evidence_file.open("x",encoding="utf-8") as f:
                json.dump(report,f,sort_keys=True,indent=2)
                f.write("\n")
        return report


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path)
    p.add_argument("toolchain",type=Path)
    p.add_argument("--removal-policy",choices=POLICIES,
                   default="required" if dist.target()=="linux-x86_64" else "practical")
    p.add_argument("--evidence",type=Path)
    a=p.parse_args()
    # A stuck macOS job previously consumed the entire runner timeout without
    # identifying a stage. SIGALRM emits the active Python frames and exits;
    # unlike a watchdog thread, it introduces no threads before forkpty().
    if sys.platform == "darwin":
        faulthandler.register(signal.SIGALRM, chain=True)
        signal.alarm(180)
    try:
        check(a.binary.resolve(strict=True),a.toolchain.resolve(strict=True),a.removal_policy,a.evidence)
    finally:
        if sys.platform == "darwin":
            signal.alarm(0)
            faulthandler.unregister(signal.SIGALRM)
    print("PASS native distribution integrity, one-command install, installed product and uninstall")

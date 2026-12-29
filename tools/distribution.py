"""Package a locally built Slay or install its verified native bundle. Never publishes."""
import argparse
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Keep the binary's version, the language package, and the adapter in agreement.
VERSION = re.search(r'version:\s*"([0-9]+\.[0-9]+\.[0-9]+)"',
                    (ROOT / "package.blood").read_text()).group(1)
TARGETS = {("linux", "x86_64"): "linux-x86_64",
           ("darwin", "arm64"): "macos-arm64",
           ("win32", "amd64"): "windows-x86_64"}


def target():
    value = TARGETS.get((sys.platform, platform.machine().lower()))
    if value is None:
        raise ValueError("unsupported host platform or architecture")
    return value


def binary_name():
    return "slay.exe" if target().startswith("windows") else "slay"


def validate_binary(data):
    """Refuse wrong-format or wrong-CPU artifacts before executing them."""
    host = target()
    if host == "linux-x86_64":
        ok = (len(data) >= 64 and data.startswith(b"\x7fELF\x02\x01")
              and data[18:20] == b"\x3e\x00")
    elif host == "macos-arm64":
        ok = len(data) >= 32 and data[:8] == bytes.fromhex("cffaedfe0c000001")
    else:
        pe = int.from_bytes(data[60:64], "little")
        ok = (len(data) >= 64 and data[:2] == b"MZ" and 64 <= pe <= len(data) - 24
              and data[pe:pe+6] == b"PE\x00\x00\x64\x86")
    if not ok:
        raise ValueError("binary does not match native target " + host)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def name():
    return f"slay-{VERSION}-{target()}.zip"


TOOLCHAIN_NOTICES = {
    'BLOOD-LICENSE': 'LICENSE',
    'BLOOD-THIRD-PARTY-NOTICES.md': 'THIRD-PARTY-NOTICES.md',
    'BLOOD-UNICODE-LICENSE.txt': 'UNICODE-LICENSE.txt',
}


def pack(binary, out, toolchain):
    data = binary.read_bytes()
    validate_binary(data)
    actual = subprocess.check_output([binary.resolve(), "--version"], timeout=15).decode().strip()
    if actual != f"v{VERSION}":
        raise ValueError(f"binary/package version mismatch: {actual!r}")
    out.mkdir(parents=True, exist_ok=True)
    archive = out / name()
    files = {binary_name(): data, "LICENSE": (ROOT / "LICENSE").read_bytes(),
             "NOTICE.md": (ROOT / "docs/NOTICE.md").read_bytes(),
             "USAGE.md": (ROOT / "docs/DISTRIBUTION.md").read_bytes()}
    files.update({dst: (toolchain/src).read_bytes() for dst, src in TOOLCHAIN_NOTICES.items()})
    with zipfile.ZipFile(archive, "x") as z:
        for path, contents in sorted(files.items()):
            info = zipfile.ZipInfo(path)  # stable DOS timestamp
            info.create_system = 3
            mode = 0o100755 if path == binary_name() else 0o100644
            info.external_attr = mode << 16
            z.writestr(info, contents, compress_type=zipfile.ZIP_DEFLATED)
    digest = sha(archive.read_bytes())
    with (out / (name() + ".sha256")).open("x", encoding="ascii", newline="\n") as f:
        f.write(f"{digest}  {name()}\n")
    return archive


def install(archive, expected, destination):
    if archive.name != name():
        raise ValueError("archive name does not match native target and version")
    data = archive.read_bytes()
    if sha(data) != expected.lower():
        raise ValueError("archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = [binary_name(), "LICENSE", "NOTICE.md", "USAGE.md", *TOOLCHAIN_NOTICES]
        if sorted(z.namelist()) != sorted(names):
            raise ValueError("unexpected, missing or duplicate archive entries")
        files = {path: z.read(path) for path in names}
    validate_binary(files[binary_name()])
    # Never update in place or replace user files. Verify all entries first.
    destination.mkdir(mode=0o700)
    for path, contents in files.items():
        with (destination/path).open("xb") as f:
            f.write(contents)
    (destination/binary_name()).chmod(0o755)


def verify_adapter(archive, expected):
    """Check the local tarball before trusting the consumer package manager."""
    filename = f"slay-npkill-adapter-{VERSION}.tgz"
    if archive.name != filename:
        raise ValueError("adapter archive name does not match version")
    data = archive.read_bytes()
    if sha(data) != expected.lower():
        raise ValueError("adapter checksum mismatch")
    names = {"package/"+x for x in ("package.json", "dist/index.js", "dist/index.d.ts", "LICENSE", "NOTICE.md")}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        members = tar.getmembers()
        if len(members) != len(names) or {m.name for m in members} != names or not all(m.isfile() for m in members):
            raise ValueError("unexpected, missing or non-file adapter entries")
        metadata = json.load(tar.extractfile("package/package.json"))
    if (metadata.get("name") != "slay-npkill-adapter" or metadata.get("version") != VERSION
        or metadata.get("private") is not True or metadata.get("exports") != "./dist/index.js"
        or metadata.get("types") != "./dist/index.d.ts" or metadata.get("scripts")):
        raise ValueError("unexpected adapter package metadata")


def pack_adapter(out):
    root = ROOT / "adapter"
    metadata = json.loads((root / "package.json").read_text())
    if metadata["version"] != VERSION:
        raise ValueError("adapter/package version mismatch")
    out.mkdir(parents=True, exist_ok=True)
    if (out/f"{metadata['name']}-{VERSION}.tgz").exists():
        raise FileExistsError("adapter archive already exists")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise RuntimeError("npm is required to package the Node adapter")
    subprocess.run([npm, "run", "build"], cwd=root, check=True)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        (stage/"dist").mkdir()
        for filename in ("index.js", "index.d.ts"):
            shutil.copyfile(root/"dist"/filename, stage/"dist"/filename)
        # Keep private:true; local installation does not require publication.
        metadata = {k: metadata[k] for k in
                    ("name", "version", "private", "type", "exports", "types", "dependencies")}
        (stage/"package.json").write_text(json.dumps(metadata, indent=2)+"\n")
        shutil.copyfile(ROOT/"LICENSE", stage/"LICENSE")
        shutil.copyfile(ROOT/"docs/NOTICE.md", stage/"NOTICE.md")
        subprocess.run([npm, "pack", "--ignore-scripts", "--pack-destination", str(out.resolve())],
                       cwd=stage, check=True)
    tarball = out/f"{metadata['name']}-{VERSION}.tgz"
    with Path(str(tarball)+".sha256").open("x", encoding="ascii", newline="\n") as f:
        f.write(f"{sha(tarball.read_bytes())}  {tarball.name}\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="action", required=True)
    pack_args = s.add_parser("pack")
    pack_args.add_argument("binary", type=Path)
    pack_args.add_argument("out", type=Path)
    pack_args.add_argument("--toolchain", type=Path, required=True, help="extracted pinned Blood release with notices")
    adapter_args = s.add_parser("pack-adapter")
    adapter_args.add_argument("out", type=Path)
    verify_args = s.add_parser("verify-adapter")
    verify_args.add_argument("archive", type=Path)
    verify_args.add_argument("sha256", help="expected digest from a trusted source")
    install_args = s.add_parser("install")
    install_args.add_argument("archive", type=Path)
    install_args.add_argument("sha256", help="expected digest from a trusted source")
    install_args.add_argument("destination", type=Path, help="a new, dedicated directory")
    a = p.parse_args()
    try:
        if a.action == "pack":
            print(pack(a.binary, a.out, a.toolchain))
        elif a.action == "pack-adapter":
            pack_adapter(a.out)
        elif a.action == "verify-adapter":
            verify_adapter(a.archive, a.sha256)
        else:
            install(a.archive, a.sha256, a.destination)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, zipfile.BadZipFile, tarfile.TarError) as e:
        p.exit(1, f"slay distribution: {e}\n")

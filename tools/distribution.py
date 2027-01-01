"""Package a locally built Slay or install its verified native bundle. Never publishes."""
import argparse
import errno
import hashlib
import io
import json
import os
import platform
import re
import shutil
import stat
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


INSTALL_RECORD = ".slay-install.json"
MAX_ARCHIVE_BYTES = 256 << 20
MAX_MEMBER_BYTES = 128 << 20


def native_members():
    return [binary_name(), "LICENSE", "NOTICE.md", "USAGE.md", *TOOLCHAIN_NOTICES]


def default_destination():
    # A single new user-owned directory; no admin, PATH or parent creation.
    return Path.home() / f"slay-{VERSION}-{target()}"


def checked_digest(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9a-fA-F]{64}",value):
        raise ValueError("expected a trusted SHA-256 digest (64 hex characters)")
    return value.lower()


def no_reparse(path, directory=False):
    info = path.lstat()
    if (getattr(info,"st_file_attributes",0) & getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400)
            or not (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))):
        raise ValueError(f"refusing a link, reparse point or unexpected file type: {path}")


def pack(binary, out, toolchain):
    # The end-user shell/PowerShell installers are pinned to the archive version.
    if f"version={VERSION}\n" not in (ROOT/"tools/install.sh").read_text() or f"$Version = '{VERSION}'" not in (ROOT/"tools/install.ps1").read_text():
        raise ValueError("standalone installer version mismatch")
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


def install(archive, expected, destination=None):
    """Install a local, independently checksummed bundle into a fresh directory."""
    destination = Path(destination if destination is not None else default_destination()).absolute()
    if archive.name != name():
        raise ValueError("archive name does not match native target and version")
    digest = checked_digest(expected)
    if archive.stat().st_size > MAX_ARCHIVE_BYTES:
        raise ValueError("native archive exceeds the supported size")
    data = archive.read_bytes()
    if sha(data) != digest:
        raise ValueError("archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = native_members()
        infos = z.infolist()
        if sorted(i.filename for i in infos) != sorted(names):
            raise ValueError("unexpected, missing or duplicate archive entries")
        if any(i.is_dir() or stat.S_IFMT(i.external_attr >> 16) not in (0,stat.S_IFREG)
               or i.file_size > MAX_MEMBER_BYTES for i in infos):
            raise ValueError("archive contains non-regular or oversized entries")
        if sum(i.file_size for i in infos) > MAX_ARCHIVE_BYTES:
            raise ValueError("expanded native archive exceeds the supported size")
        files = {path: z.read(path) for path in names}
    validate_binary(files[binary_name()])
    # Never update in place, create unrelated parents or replace user files.
    # A failed/interrupted install retains the partial directory for inspection.
    destination.mkdir(mode=0o700)
    no_reparse(destination,directory=True)
    for path, contents in files.items():
        with (destination/path).open("xb") as f:
            f.write(contents)
    (destination/binary_name()).chmod(0o755)
    record = {"schema":1,"version":VERSION,"target":target(),
              "directory":str(destination.resolve()),"archive_sha256":digest,
              "members":{key:sha(value) for key,value in files.items()}}
    with (destination/INSTALL_RECORD).open("x",encoding="utf-8",newline="\n") as f:
        json.dump(record,f,sort_keys=True,indent=2)
        f.write("\n")
    return destination


def uninstall(destination=None):
    """Remove only verified installed package members, not arbitrary contents."""
    destination = Path(destination if destination is not None else default_destination()).absolute()
    no_reparse(destination,directory=True)
    marker = destination/INSTALL_RECORD
    no_reparse(marker)
    if marker.stat().st_size > 16384:
        raise ValueError("installation record exceeds the supported size")
    record = json.loads(marker.read_text(encoding="utf-8"))
    if not isinstance(record,dict) or set(record) != {"schema","version","target","directory","archive_sha256","members"}:
        raise ValueError("unexpected installation record")
    if (record["schema"] != 1 or record["version"] != VERSION or record["target"] != target()
            or record["directory"] != str(destination.resolve())):
        raise ValueError("installation record does not match this location and installer version")
    checked_digest(record["archive_sha256"])
    members = record["members"]
    names = native_members()
    if not isinstance(members,dict) or set(members) != set(names):
        raise ValueError("unexpected installation members")
    present = []
    # Complete verification before removing anything. Missing files can be
    # remnants of an interrupted earlier uninstall; never remove altered data.
    for name in names:
        digest = checked_digest(members[name])
        path = destination/name
        try:
            no_reparse(path)
        except FileNotFoundError:
            continue
        if path.stat().st_size > MAX_MEMBER_BYTES or sha(path.read_bytes()) != digest:
            raise ValueError(f"installed member changed; inspect it manually: {name}")
        present.append(path)
    # Executable is first: e.g. a running Windows binary fails before notices.
    # Never recursively delete the install dir, or follow any link to a file.
    for path in present:
        no_reparse(path)
        path.unlink()
    marker.unlink()
    try:
        destination.rmdir()
    except OSError as error:
        if error.errno not in (errno.ENOTEMPTY,errno.EEXIST):
            raise
    return destination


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
        subprocess.run([npm, "pack", "--offline", "--ignore-scripts", "--pack-destination", str(out.resolve())],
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
    install_args.add_argument("destination", type=Path, nargs="?", help="a new, dedicated directory (default: user home/versioned platform folder)")
    uninstall_args = s.add_parser("uninstall")
    uninstall_args.add_argument("destination", type=Path, nargs="?", help="the directory recorded by the matching installer")
    a = p.parse_args()
    try:
        if a.action == "pack":
            print(pack(a.binary, a.out, a.toolchain))
        elif a.action == "pack-adapter":
            pack_adapter(a.out)
        elif a.action == "verify-adapter":
            verify_adapter(a.archive, a.sha256)
        elif a.action == "install":
            folder = install(a.archive, a.sha256, a.destination)
            print(f"Installed: {folder/binary_name()}")
            print("No PATH or system settings changed; run the executable by its absolute path.")
        else:
            folder = uninstall(a.destination)
            print(f"Removed verified Slay files from: {folder}")
            if folder.exists():
                print("Unrelated files were preserved.")
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, zipfile.BadZipFile, tarfile.TarError) as e:
        p.exit(1, f"slay distribution: {e}\n")

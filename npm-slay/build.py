#!/usr/bin/env python3
"""Build a pinned source preview under the npm package, not the user home.

Build helpers adapted from tools/preview_install.py (SLAY PR #38).
"""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile

SOURCE = "https://github.com/ThunderKhan/slay.git"
REVISION = "57a1b92db217defad6b85bb2efaf85bf829ea79a"
VERSION = "0.1.0"
BLOOD_VERSION = "0.0.26"
COMPILER_RELEASE = f"https://github.com/anomalyco/blood/releases/download/v{BLOOD_VERSION}/"
TARGETS = {
    ("linux", "x86_64"): ("linux-x86_64", "blood-0.0.26-linux-x86_64.tar.gz", "48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6"),
    ("darwin", "arm64"): ("macos-arm64", "blood-0.0.26-macos-arm64.tar.gz", "d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028"),
    ("win32", "amd64"): ("windows-x86_64", "blood-0.0.26-windows-x86_64.zip", "99ce754484151e748bb0a02d67c5e2889c25ba56f1b1a805a28bc4d96d3f3cbb"),
}


def log(message):
    print(message, file=sys.stderr, flush=True)


def need(name, path=None):
    found = shutil.which(name, path=path)
    if not found:
        raise RuntimeError(f"{name} is required for this source-preview install. Install the prerequisite and retry.")
    return found


def run(argv, cwd=None, env=None, capture=False, timeout=600):
    # Capture stdout only for a small known machine response. Other messages
    # go to stderr so the caller can receive exactly one verified directory.
    result = subprocess.run([str(x) for x in argv], cwd=cwd, env=env,
                            stdout=subprocess.PIPE if capture else sys.stderr,
                            stderr=sys.stderr, check=True, timeout=timeout)
    return result.stdout.decode("utf-8", errors="strict").strip() if capture else None


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def native_target():
    machine = platform.machine().lower()
    # Reject an x64 emulated Python process on an ARM Windows OS rather than
    # downloading an incompatible kit. Native install also checks actual OS.
    if sys.platform == "win32" and os.environ.get("PROCESSOR_ARCHITEW6432", "").lower() == "arm64":
        machine = "arm64"
    if (sys.platform, machine) not in TARGETS:
        raise RuntimeError(f"Unsupported preview host: {sys.platform}/{machine}. Supported: Linux x86-64, macOS arm64, Windows x86-64.")
    return TARGETS[(sys.platform, machine)]


def checked_source(work, git):
    source = work/"source"
    source.mkdir()
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    # No branch/latest resolution; fetch exactly the reviewed public commit.
    run([git,"init","-q",source],env=env)
    run([git,"-C",source,"fetch","--no-tags","--depth=1",SOURCE,REVISION],env=env)
    run([git,"-C",source,"checkout","-q","--detach","FETCH_HEAD"],env=env)
    if run([git,"-C",source,"rev-parse","HEAD"],env=env,capture=True) != REVISION:
        raise RuntimeError("Source revision mismatch; refusing to build")
    return source


def unpack_compiler(archive, destination):
    destination.mkdir()
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as z:
            for entry in z.infolist():
                name = entry.filename.replace("\\","/")
                path = PurePosixPath(name)
                if path.is_absolute() or ".." in path.parts or any(":" in part for part in path.parts) or stat.S_ISLNK(entry.external_attr >> 16):
                    raise RuntimeError("Unexpected compiler ZIP entry")
            z.extractall(destination)
    else:
        # Python 3.12's data filter refuses unsafe special files and out-of-
        # tree links. Only the independently checksummed pinned kit is opened.
        with tarfile.open(archive, "r:gz") as tar:
            tar.extractall(destination, filter="data")


def compiler_kit(work, asset, expected, curl):
    archive = work/asset
    log(f"Downloading checksum-pinned Blood {BLOOD_VERSION} compiler ({asset})...")
    run([curl,"--fail","--silent","--show-error","--location","--proto","=https",
         "--proto-redir","=https","--max-time","300","--max-filesize",str(256<<20),
         COMPILER_RELEASE+asset,"-o",archive],timeout=330)
    if archive.stat().st_size > 256<<20 or digest(archive) != expected:
        raise RuntimeError("Compiler archive checksum or size mismatch")
    directory = work/"compiler"
    unpack_compiler(archive,directory)
    name = "blood.exe" if sys.platform == "win32" else "blood"
    binaries = [p for p in directory.rglob(name) if p.is_file() and not p.is_symlink()]
    notices = [p.parent for p in directory.rglob("THIRD-PARTY-NOTICES.md")
               if p.is_file() and not p.is_symlink() and (p.parent/"LICENSE").is_file()
               and (p.parent/"UNICODE-LICENSE.txt").is_file()]
    if len(binaries) != 1 or len(notices) != 1:
        raise RuntimeError("Unexpected compiler executable or notices layout")
    return binaries[0], notices[0]


def build_prerequisites():
    curl = need("curl.exe" if sys.platform == "win32" else "curl")
    path = os.environ.get("PATH","")
    if not shutil.which("clang",path=path) and sys.platform == "win32":
        # A conventional installed LLVM can be used for the build subprocess
        # without changing the caller's PATH or installing anything globally.
        clang_dir = Path(os.environ.get("ProgramFiles",r"C:\Program Files"))/"LLVM"/"bin"
        if (clang_dir/"clang.exe").is_file():
            path = str(clang_dir) + (os.pathsep+path if path else "")
    clang = need("clang",path)
    if sys.platform != "win32":
        need("unzip")
        if not (shutil.which("sha256sum") or shutil.which("shasum")):
            raise RuntimeError("sha256sum or shasum is required by the native installer")
    version = run([clang,"--version"],capture=True)
    major = re.search(r"clang version (\d+)",version,re.IGNORECASE)
    if not major or int(major.group(1)) < 16:
        raise RuntimeError("Clang 16+ is required for the source-preview build")
    log("Using local Clang: " + version.splitlines()[0])
    return curl,path


def native_installer_env():
    """Do not pass the caller's PS7 module search path into Windows PowerShell 5.1.

    The pinned script uses the platform's built-in cmdlets (Get-FileHash).
    Allow the child to initialize its own default module path; no profile,
    local machine setting, or caller environment is changed.
    """
    env = dict(os.environ)
    if sys.platform == "win32":
        for key in list(env):
            if key.casefold() == "psmodulepath":
                del env[key]
    return env


def native_installer(source):
    if sys.platform == "win32":
        return [need("powershell.exe"),"-NoProfile","-NonInteractive","-File",source/"tools"/"install.ps1"]
    return [need("sh"),source/"tools"/"install.sh"]


def smoke(executable,work):
    if run([executable,"--version"],capture=True,timeout=15) != f"v{VERSION}":
        raise RuntimeError("Installed executable version mismatch")
    project = work/"read-only-smoke"
    target = project/"project"/"node_modules"
    target.mkdir(parents=True)
    marker = target/"keep.txt"
    marker.write_bytes(b"Slay preview: disposable read-only fixture\n")
    data = json.loads(run([executable,"-d",project,"-t","node_modules","--no-stats",
                           "--include-sensitive","--json"],cwd=project,capture=True,timeout=30))
    rows = data["results"]
    if (data["version"] != 1 or len(rows) != 1 or Path(rows[0]["path"]).resolve() != target.resolve()
            or "deletion" in rows[0] or marker.read_bytes() != b"Slay preview: disposable read-only fixture\n"):
        raise RuntimeError("Installed read-only fixture verification failed; PATH not activated")



def main():
    if sys.version_info < (3, 12):
        raise RuntimeError("SLAY source preview requires Python 3.12 or later")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        raise RuntimeError("Use a user-owned npm prefix without sudo")
    target, asset, expected = native_target()
    curl, build_path = build_prerequisites()
    git = need("git")
    root = Path(sys.argv[1]).resolve(strict=True)  # private mkdtemp staging, never the checkout
    destination = root / ".slay-native"
    if os.path.lexists(destination):
        raise RuntimeError("Package runtime already exists; refusing to overwrite it")
    with tempfile.TemporaryDirectory(prefix="slay-npm-build-") as temporary:
        work = Path(temporary).resolve()
        source = checked_source(work, git)
        compiler, notices = compiler_kit(work, asset, expected, curl)
        home = work / "build-home"
        home.mkdir(mode=0o700)
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                   XDG_CONFIG_HOME=str(home), XDG_CACHE_HOME=str(home),
                   GIT_TERMINAL_PROMPT="0", PATH=str(compiler.parent) + os.pathsep + build_path)
        if sys.platform == "win32":
            for key, part in (("LOCALAPPDATA", "Local"), ("APPDATA", "Roaming")):
                (home / part).mkdir()
                env[key] = str(home / part)
        name = "slay.exe" if sys.platform == "win32" else "slay"
        exe = work / name
        run([compiler, "pkg", "fetch"], cwd=source, env=env)
        run([git, "diff", "--exit-code", "--", "package.lock"], cwd=source, env=env)
        run([compiler, "build", "--frozen", "--release", "-o", exe], cwd=source, env=env)
        bundle = work / "bundle"
        run([sys.executable, "-I", source / "tools" / "distribution.py", "pack", exe,
             bundle, "--toolchain", notices], cwd=source, env=env)
        archive = bundle / f"slay-{VERSION}-{target}.zip"
        installer = native_installer(source)
        # The independent compiler digest and source commit are fixed. This archive
        # digest verifies this local build; it is NOT a published binary checksum.
        sha = digest(archive)
        if sys.platform == "win32":
            args = ["install", "-Archive", archive, "-Sha256", sha, "-Destination", destination]
            check = ["bin-dir", "-Destination", destination]
        else:
            args = ["install", archive, sha, destination]
            check = ["bin-dir", destination]
        installer_env = native_installer_env()
        run([*installer, *args], cwd=source, env=installer_env)
        run([*installer, *check], cwd=source, env=installer_env)
        smoke(destination / name, work)
        stamp = {"revision": REVISION, "sha256": digest(destination / name), "target": target}
        with (destination / "verified.json").open("x", encoding="utf-8") as record:
            json.dump(stamp, record)
        log(f"SLAY v{VERSION} native source preview ready ({target}, {REVISION[:12]})")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, tarfile.TarError, zipfile.BadZipFile) as exc:
        sys.exit(f"SLAY source install: {exc}")

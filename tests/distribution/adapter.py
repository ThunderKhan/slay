"""Install the staged tgz into a new npm consumer, not the adapter source folder."""
import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
import distribution as dist


def prepare_consumer(consumer, archive, package):
    """Pin the packed adapter and its runtime graph, without registry metadata."""
    consumer.mkdir()
    locked = json.loads((ROOT / "adapter/package-lock.json").read_text())["packages"]
    if locked[""]["dependencies"] != package["dependencies"]:
        raise ValueError("packed adapter runtime dependencies differ from the source lock")
    name = package["name"]
    tarball = "file:" + Path(os.path.relpath(archive, consumer)).as_posix()
    manifest = {"name": "slay-local-check", "private": True, "type": "module",
                "dependencies": {name: tarball}}
    # npm ci caches the exact tarballs from the adapter lock, not necessarily
    # the registry listings used by an unlocked npm install. A fresh consumer
    # must not accidentally depend on metadata left by a prior online install.
    packages = {key: entry for key, entry in locked.items() if key and not entry.get("dev")}
    packages[""] = {"name": manifest["name"], "dependencies": manifest["dependencies"]}
    integrity = base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode("ascii")
    packages["node_modules/" + name] = {
        "version": package["version"], "resolved": tarball, "integrity": "sha512-" + integrity,
        "dependencies": package["dependencies"],
    }
    (consumer / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
    (consumer / "package-lock.json").write_text(json.dumps({
        "name": manifest["name"], "lockfileVersion": 3, "requires": True, "packages": packages,
    }), encoding="utf-8")


def run(binary,toolchain):
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP")) as tmp:
        root = Path(tmp)
        bundle = dist.pack(binary, root/"native", toolchain)
        installed = root/"native install"
        dist.install(bundle, dist.sha(bundle.read_bytes()), installed)
        binary = installed/dist.binary_name()
        dist.pack_adapter(root)
        archive = next(root.glob("*.tgz"))
        digest = Path(str(archive)+".sha256").read_text().split()[0]
        dist.verify_adapter(archive,digest)
        try:
            dist.verify_adapter(archive,"0"*64)
        except ValueError:
            pass
        else:
            raise AssertionError("unchecked adapter archive accepted")
        with tarfile.open(archive, "r:gz") as tar:
            assert set(tar.getnames()) == {f"package/{x}" for x in
                ["package.json","dist/index.js","dist/index.d.ts","LICENSE","NOTICE.md"]}
            package = json.load(tar.extractfile("package/package.json"))
        consumer = root/"consumer"
        prepare_consumer(consumer, archive, package)
        subprocess.run([npm, "ci", "--offline", "--ignore-scripts", "--no-audit", "--no-fund"],
                       cwd=consumer, check=True, timeout=150)
        # Typecheck against the actual tarball dependency, not the source tree.
        types = consumer/"api.mts"
        types.write_text("""
import type {Observable} from 'rxjs';
import {Npkill, type ScanOptions, type ScanResult} from 'slay-npkill-adapter';
const opts: ScanOptions = {targets: ['node_modules']};
const result: Observable<ScanResult> = new Npkill().startScan$('unused', opts);
""")
        tsc = ROOT/"adapter/node_modules/typescript/bin/tsc"
        subprocess.run(["node", tsc, "--strict", "--module", "nodenext", "--target", "es2022", "--noEmit", types],
                       cwd=consumer, check=True, timeout=30)
        target = root/"fixture"/"node_modules"
        target.mkdir(parents=True)
        probe = consumer/"probe.mjs"
        probe.write_text("""
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {lastValueFrom,toArray} from 'rxjs';
import {Npkill} from 'slay-npkill-adapter';
const api = new Npkill();
assert.equal(api.getVersion(), process.argv[3]);
const rows = await lastValueFrom(api.startScan$(process.argv[2], {targets:['node_modules']}).pipe(toArray()));
assert.deepEqual(rows.map(row => resolve(row.path)), [resolve(process.argv[2], 'node_modules')]);
""")
        home = root/"home"
        home.mkdir()
        subprocess.run(["node",probe,target.parent,dist.VERSION], env=dict(os.environ,SLAY_BIN=str(binary), HOME=str(home), USERPROFILE=str(home), XDG_CONFIG_HOME=str(home)),
                       cwd=consumer,check=True,timeout=20)
        subprocess.run([npm,"uninstall","--offline","--ignore-scripts","--no-audit","--no-fund", "slay-npkill-adapter"],
                       cwd=consumer,check=True,timeout=30)
        assert not (consumer/"node_modules"/"slay-npkill-adapter").exists()
        assert target.is_dir()
        # The consumer retained no dependency and the dedicated native install is removable.
        dist.uninstall(installed)
        assert not installed.exists()


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
    print("PASS local npm adapter tarball install, real scan, and uninstall")

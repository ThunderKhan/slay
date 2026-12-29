"""Install the staged tgz into a new npm consumer, not the adapter source folder."""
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


def run(binary):
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        dist.pack_adapter(root)
        archive = next(root.glob("*.tgz"))
        assert Path(str(archive)+".sha256").read_text().split()[0] == dist.sha(archive.read_bytes())
        with tarfile.open(archive, "r:gz") as tar:
            assert set(tar.getnames()) == {f"package/{x}" for x in
                ["package.json","dist/index.js","dist/index.d.ts","LICENSE","NOTICE.md"]}
        consumer = root/"consumer"
        consumer.mkdir()
        (consumer/"package.json").write_text(json.dumps({"name":"slay-local-check","private":True,"type":"module"}))
        subprocess.run([npm,"install","--ignore-scripts","--no-audit","--no-fund",archive],
                       cwd=consumer,check=True,timeout=150)
        target = root/"fixture"/"node_modules"
        target.mkdir(parents=True)
        probe = consumer/"probe.mjs"
        probe.write_text("""
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {lastValueFrom,toArray} from 'rxjs';
import {Npkill} from 'slay-npkill-adapter';
const api = new Npkill();
const rows = await lastValueFrom(api.startScan$(process.argv[2], {targets:['node_modules']}).pipe(toArray()));
assert.deepEqual(rows.map(row => resolve(row.path)), [resolve(process.argv[2], 'node_modules')]);
""")
        subprocess.run(["node",probe,target.parent], env=dict(os.environ,SLAY_BIN=str(binary)),
                       cwd=consumer,check=True,timeout=20)
        subprocess.run([npm,"uninstall","--ignore-scripts","--no-audit","--no-fund", "slay-npkill-adapter"],
                       cwd=consumer,check=True,timeout=30)
        assert not (consumer/"node_modules"/"slay-npkill-adapter").exists()
        assert target.is_dir()


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
    print("PASS local npm adapter tarball install, real scan, and uninstall")

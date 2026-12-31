"""Install the staged tgz into a new npm consumer, not the adapter source folder."""
import argparse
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
from installed_product import POLICIES, SUCCESS_POLICIES, validate_policy, snapshot, directory_link, identity, native_path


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


def verify_deletion(consumer, root, env, policy):
    # The installed tarball, not the adapter source tree, invokes its
    # matching extracted native executable. All paths are generated here.
    fixture = root/'adapter deletion fixtures'
    target = fixture/'approved'/'node_modules'
    target.mkdir(parents=True)
    (target/'nested').mkdir()
    (target/'nested'/'marker').write_bytes(b'approved disposable target')
    outside = fixture/'outside'
    outside_candidate = outside/'node_modules'
    outside_candidate.mkdir(parents=True)
    marker = outside_candidate/'marker'
    marker.write_bytes(b'outside preserved')
    sibling = fixture/'ordinary.txt'
    sibling.write_bytes(b'non-target preserved')
    reserved = fixture/('.slay-'+'ab'*16)/'node_modules'
    reserved.mkdir(parents=True)
    (reserved/'marker').write_bytes(b'recovery name protected')
    protected = fixture/'synthetic home'/'node_modules'
    (protected/'nested').mkdir(parents=True)
    (protected/'nested'/'marker').write_bytes(b'protected generated home')
    alias = fixture/'ancestor shortcut'
    link_kind = directory_link(alias,outside,env)
    initial = snapshot(fixture)
    marker_id = identity(marker)
    sibling_id = identity(sibling)
    protected_ids = {p:identity(p) for p in (reserved,reserved/'marker',protected,protected/'nested'/'marker',alias)}
    target_id = identity(target)
    leaf_id = identity(target/'nested'/'marker')

    script = consumer/'delete-probe.mjs'
    script.write_text("""
import assert from 'node:assert/strict';
import {lastValueFrom,toArray} from 'rxjs';
import {Npkill} from 'slay-npkill-adapter';
const [mode,path] = process.argv.slice(2);
assert.ok(['preview','live','lexical-preview','lexical-live'].includes(mode));
const lexical = mode.startsWith('lexical-');
const deletion = lastValueFrom(new Npkill().delete$(path,{dryRun:mode.endsWith('preview')}).pipe(toArray()));
if (lexical) {
  const message = 'Invalid Windows deletion path component';
  await assert.rejects(deletion,error => error instanceof Error && error.message === message);
  console.log(JSON.stringify({validationError:message}));
} else {
  const results = await deletion;
  assert.equal(results.length,1);
  console.log(JSON.stringify(results[0]));
}
""", encoding='utf-8')

    def call(path, expected, preview=False, child_env=env):
        result = subprocess.run(['node',script,'preview' if preview else 'live',path],
                                cwd=consumer,env=child_env,check=True,capture_output=True,
                                encoding='utf-8',timeout=30)
        row = json.loads(result.stdout)
        assert native_path(row['path']) == native_path(path) and row['success'] is expected, row
        if expected:
            assert 'error' not in row,row
        else:
            assert isinstance(row.get('error',{}).get('message'),str) and row['error']['message'],row
        return row

    # Public adapter dry-run is simulated: it must not dispatch the native
    # removal. Check the real installed consumer against the complete tree.
    call(target,True,preview=True)
    assert snapshot(fixture) == initial and identity(marker) == marker_id
    assert identity(target) == target_id and identity(target/'nested'/'marker') == leaf_id
    supported = policy in SUCCESS_POLICIES
    call(target,supported)
    expected = initial
    if supported:
        prefix = target.relative_to(fixture).as_posix()
        expected = {k:v for k,v in initial.items() if k!=prefix and not k.startswith(prefix+'/')}
    assert snapshot(fixture) == expected
    if not supported:
        assert identity(target) == target_id and identity(target/'nested'/'marker') == leaf_id
    # An explicitly absent path is a no-op on supported policies. On an
    # unsupported host, it is not evidence of a functioning native remover.
    missing = target if supported else fixture/'missing target'
    call(missing,supported)
    assert snapshot(fixture) == expected
    if os.name == 'nt':
        # Exact raw Windows recovery component validation rejects via the
        # Observable before simulation, normalization or a native dispatch.
        # A nonexistent executable makes an accidental dispatch incapable of
        # mutation; it would emit a failed DeleteResult, not the exact error.
        absent_exe = fixture/'absent native executable.exe'
        assert not absent_exe.exists()
        lexical_env = dict(env,SLAY_BIN=str(absent_exe))
        for mode in ('lexical-preview','lexical-live'):
            result = subprocess.run(['node',script,mode,reserved],cwd=consumer,
                                    env=lexical_env,check=True,capture_output=True,
                                    encoding='utf-8',timeout=30)
            assert json.loads(result.stdout)=={'validationError':'Invalid Windows deletion path component'},result
            assert snapshot(fixture) == expected and identity(marker) == marker_id
            assert all(identity(p)==original for p,original in protected_ids.items())
    else:
        call(reserved,False)
        assert snapshot(fixture) == expected and identity(marker) == marker_id
        assert all(identity(p)==original for p,original in protected_ids.items())
    call(alias/'node_modules',False)
    assert snapshot(fixture) == expected and identity(marker) == marker_id
    assert all(identity(p)==original for p,original in protected_ids.items())
    if policy == 'practical':
        for home in (protected,protected/'nested'):
            call(protected,False,child_env=dict(env,HOME=str(home),USERPROFILE=str(home)))
            assert snapshot(fixture) == expected
            assert all(identity(p)==original for p,original in protected_ids.items())
    assert identity(sibling) == sibling_id and identity(marker) == marker_id
    print(f'PASS installed adapter delete$ {policy}: simulated dry run, exact live outcome, absent path, reserved/ancestor-{link_kind} refusal and sentinels')


def run(binary,toolchain,policy):
    validate_policy(policy)
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP")) as tmp:
        root = Path(tmp).resolve()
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
import {Npkill, type ScanOptions, type ScanResult, type DeleteResult} from 'slay-npkill-adapter';
const opts: ScanOptions = {targets: ['node_modules']};
const result: Observable<ScanResult> = new Npkill().startScan$('unused', opts);
const deletion: Observable<DeleteResult> = new Npkill().delete$('unused',{dryRun:true});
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
        env=dict(os.environ,SLAY_BIN=str(binary),HOME=str(home),USERPROFILE=str(home),XDG_CONFIG_HOME=str(home))
        subprocess.run(["node",probe,target.parent,dist.VERSION],env=env,
                       cwd=consumer,check=True,timeout=20)
        verify_deletion(consumer,root,env,policy)
        subprocess.run([npm,"uninstall","--offline","--ignore-scripts","--no-audit","--no-fund", "slay-npkill-adapter"],
                       cwd=consumer,check=True,timeout=30)
        assert not (consumer/"node_modules"/"slay-npkill-adapter").exists()
        assert target.is_dir()
        # The consumer retained no dependency and the dedicated native install is removable.
        dist.uninstall(installed)
        assert not installed.exists()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary',type=Path)
    parser.add_argument('toolchain',type=Path)
    parser.add_argument('--removal-policy',choices=POLICIES,
                        default='required' if dist.target()=='linux-x86_64' else 'practical')
    args = parser.parse_args()
    run(args.binary.resolve(strict=True),args.toolchain.resolve(strict=True),args.removal_policy)
    print("PASS local npm adapter tarball install, real scan, and uninstall")

import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, lstatSync, readFileSync, rmSync, unlinkSync, writeFileSync, utimesSync, symlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join, resolve, sep } from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { verifyRelativeReadPaths } from './api_file_reads.mjs';

const binary = resolve(process.argv[2]);
const adapter = fileURLToPath(new URL('../../adapter/package.json', import.meta.url));
const require = createRequire(adapter);
const { Npkill } = await import(pathToFileURL(require.resolve('./dist/index.js')).href);
const { lastValueFrom, toArray, timeout } = require('rxjs');
const api = new Npkill({ binary });
const oracle = process.argv[3]
  ? new (await import(pathToFileURL(join(resolve(process.argv[3]), 'lib/index.js')).href)).Npkill()
  : null;
const root = mkdtempSync(join(process.env.RUNNER_TEMP || tmpdir(), 'slay-alias-'));
const options = { targets: ['node_modules'] };
const link = (source, destination) => symlinkSync(source, destination, process.platform === 'win32' ? 'junction' : 'dir');
const scan = (impl, path, opts = options) => lastValueFrom(
  impl.startScan$(path, opts).pipe(toArray(), timeout(20000)),
);
const sorted = rows => rows.sort((a, b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0);
const call = args => {
  const res = spawnSync(binary, args, { encoding: 'utf8', timeout: 15000, windowsHide: true });
  assert.ifError(res.error);
  return res;
};
// The caller's lexical root (including an explicit alias) is part of the
// reference exclusion domain. A root match completes without any result,
// but a child-only pattern must not suppress the entire scan.
async function verifyRootExclusions(parent) {
  const physical = join(parent, 'Physical root');
  const alias = join(parent, 'Lexical root');
  const name = basename(alias);
  const child = join(physical, name, 'node_modules');
  const sibling = join(physical, 'sibling', 'node_modules');
  mkdirSync(child, { recursive: true });
  mkdirSync(sibling, { recursive: true });
  const markers = [child, sibling].map(path => join(path, 'sentinel.txt'));
  for (const path of markers) writeFileSync(path, 'preserve', { flag: 'wx' });
  const before = markers.map(path => lstatSync(path));
  link(physical, alias);
  const both = [join(alias, name, 'node_modules'), join(alias, 'sibling', 'node_modules')].sort();
  const one = [join(alias, 'sibling', 'node_modules')];
  const match = [alias, alias + sep + sep, name, name + sep + sep,
    parent + sep + 'unused' + sep + '..' + sep + name,
    'unused/..', '././', '../' + name];
  if (process.platform === 'win32') match.push(alias.replaceAll('\\', '/'));
  const cases = [
    ...match.map(pattern => [pattern, []]),
    ...[physical, basename(physical), name.toUpperCase(), join(parent, name.toUpperCase())].map(pattern => [pattern, both]),
    ['./' + name, one], ['**/' + name, one], ['**/' + name + '/', one], ['**/unmatched', both],
  ];
  async function expectRows(path, exclude, expected) {
    const opts = { ...options, exclude };
    if (oracle) assert.deepEqual(sorted(await scan(oracle, path, opts)).map(row => row.path), expected, exclude);
    assert.deepEqual(sorted(await scan(api, path, opts)).map(row => row.path), expected, exclude);
  }
  for (const [pattern, expected] of cases) await expectRows(alias, [pattern], expected);
  const invalid = ['.', './', './//', '**/', '**/../x', '**/./x', '**//x'];
  if (process.platform === 'win32') invalid.push('.\\', String.raw`foo\*`, String.raw`**\suffix`);
  else invalid.push(String.raw`foo\\*`);
  for (const pattern of invalid) {
    for (const exclude of [[pattern], [alias, pattern], [pattern, alias]]) {
      if (oracle) await assert.rejects(scan(oracle, alias, { ...options, exclude }), /Invalid exclude pattern|Unsupported exclude pattern/);
      await assert.rejects(scan(api, alias, { ...options, exclude }), /Read-only scan refused/);
    }
  }
  await expectRows(alias, [], both); // scan state is released after zero results and invalid patterns
  // The same behavior must be enforced by the fixed native protocol, not
  // only by a TypeScript-side precheck that an internal caller could bypass.
  const config = join(parent, 'root-exclude.json');
  for (const [exclude, ok] of [[[alias], true], [[alias, '.'], false], [[alias, '**/../x'], false], [['**/../x', alias], false]]) {
    writeFileSync(config, JSON.stringify({ profiles: { api: { description: 'root exclusion test', targets: options.targets } }, exclude }));
    const response = call(['--internal-v1', 'scan', alias, config, 'default']);
    assert.equal(response.status, ok ? 0 : 1);
    assert.equal(response.stdout, '');
  }
  if (process.platform !== 'win32') {
    // Decode literal wildcard/backslash spelling just for comparison with
    // this real name; no pattern expansion or physical-root substitution.
    const literalName = 'literal\\?';
    const literal = join(parent, literalName);
    const target = join(literal, 'project', 'node_modules');
    mkdirSync(target, { recursive: true });
    const marker = join(target, 'sentinel.txt');
    writeFileSync(marker, 'preserve', { flag: 'wx' });
    const escaped = path => path.replace(/[\\*?]/g, '\\$&');
    await expectRows(literal, [escaped(literalName)], []);
    await expectRows(literal, [escaped(literal)], []);
    assert.equal(readFileSync(marker, 'utf8'), 'preserve');
  }
  for (const [i, path] of markers.entries()) {
    assert.equal(readFileSync(path, 'utf8'), 'preserve');
    assert.equal(lstatSync(path).ino, before[i].ino);
    assert.equal(lstatSync(path).mtimeMs, before[i].mtimeMs);
  }
  console.log('PASS API root exclusions, lexical aliases, child patterns, malformed-pattern precedence and sentinels');
}

try {
  await verifyRootExclusions(root);
  const relativeRoot = join(root, 'relative-native');
  mkdirSync(relativeRoot);
  const once = stream => lastValueFrom(stream.pipe(timeout(15000)));
  await verifyRelativeReadPaths(api, once, toArray, relativeRoot, true);
  if (oracle) {
    const oracleRoot = join(root, 'relative-reference');
    mkdirSync(oracleRoot);
    await verifyRelativeReadPaths(oracle, once, toArray, oracleRoot);
  }
  console.log('PASS whitespace-only relative reads on real fixture names; no deletion authorization change');
  const physical = join(root, 'real root');
  const alias = join(root, 'linked root');
  const other = join(root, 'unrelated');

  const add = (base, name) => {
    const dir = join(base, name, 'node_modules');
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, 'keep'), 'preserve');
    return dir;
  };
  const a = add(physical, 'alpha');
  const b = add(physical, 'beta');
  const outside = add(other, 'outside');
  const ignored = add(join(physical, '.git'), 'nested');
  link(physical, alias);
  link(other, join(physical, 'nested link'));
  link(outside, join(physical, 'alpha', 'node_modules-link'));
  // A descendant link with an exact target name must not become a candidate.
  mkdirSync(join(physical, 'fake'));
  link(outside, join(physical, 'fake', 'node_modules'));

  assert.equal(api.validateRoot(alias).isValid, true);
  const ap = join(alias, 'alpha', 'node_modules');
  const bp = join(alias, 'beta', 'node_modules');
  const gp = join(alias, '.git', 'nested', 'node_modules');
  const cases = [
    [options, [ap, bp]],
    [{ ...options, exclude: [join(alias, 'alpha')] }, [bp]],
    [{ ...options, exclude: [join(physical, 'alpha')] }, [ap, bp]],
    [{ ...options, exclude: ['beta/node_modules'] }, [ap]],
    [{ ...options, useDefaultIgnore: false }, [gp, ap, bp]],
    [{ ...options, performRiskAnalysis: false }, [ap, bp]],
  ];
  for (const [opts, paths] of cases) {
    const current = sorted(await scan(api, alias, opts));
    assert.deepEqual(current.map(row => row.path), [...paths].sort());
    if (opts.performRiskAnalysis === false) assert(current.every(row => !('riskAnalysis' in row)));
    if (oracle) assert.deepEqual(current, sorted(await scan(oracle, alias, opts)));
  }
  assert.deepEqual(sorted(await scan(api, physical)).map(row => row.path), [a, b].sort());
  const linkedNewest = join(physical, 'src', 'latest.txt');
  mkdirSync(join(physical, 'src'));
  writeFileSync(linkedNewest, 'newest');
  utimesSync(linkedNewest, 1700000000, 1700000000);
  const externalNewer = join(other, 'outside-newer.txt');
  writeFileSync(externalNewer, 'must not follow');
  utimesSync(externalNewer, 1900000000, 1900000000);
  const newest = impl => lastValueFrom(impl.getNewestFile$(alias).pipe(timeout(15000)));
  const observed = await newest(api);
  assert.deepEqual(observed, { path: join(alias, 'src', 'latest.txt'), name: 'latest.txt', modificationTime: 1700000000000 });
  if (oracle) assert.deepEqual(observed, await newest(oracle));
  const epochDir = join(root, 'epoch-directory');
  const epochAlias = join(root, 'epoch-alias');
  mkdirSync(epochDir);
  link(epochDir, epochAlias);
  const epochFile = join(epochDir, 'zero.txt');
  writeFileSync(epochFile, 'real epoch timestamp');
  utimesSync(epochFile, 0, 0);
  const epoch = impl => lastValueFrom(impl.getNewestFile$(epochAlias).pipe(timeout(15000)));
  const epochResult = await epoch(api);
  assert.deepEqual(epochResult, { path: join(epochAlias, 'zero.txt'), name: 'zero.txt', modificationTime: 0 });
  if (oracle) assert.deepEqual(epochResult, await epoch(oracle));
  const file = join(physical, 'ordinary.txt');
  writeFileSync(file, 'keep');
  await assert.rejects(scan(api, file));
  await assert.rejects(lastValueFrom(api.getNewestFile$(file)));
  await assert.rejects(scan(api, join(root, 'missing')));
  assert.equal(call(['--json', '--no-stats', '-d', alias]).status, 1, 'ordinary CLI root guard changed');

  const config = join(root, 'scan.json');
  writeFileSync(config, JSON.stringify({ profiles: { api: { description: 'test', targets: options.targets } }, exclude: [] }));
  // Internal protocol is intentionally fixed-arity and read-only.
  for (const bad of [
    ['--internal-v1', 'scan', alias],
    ['--internal-v1', 'scan', alias, config, '--delete-all'],
    ['--internal-v1', 'scan', alias, config, 'default', '--delete-all', '-y'],
    ['--internal-v1', 'scan', alias, config, 'default', '--targets', 'node_modules'],
  ]) {
    const denied = call(bad);
    assert.notEqual(denied.status, 0);
    assert.equal(denied.stdout, '');
  }
  writeFileSync(config, JSON.stringify({ profiles: { api: { description: 'test', targets: options.targets } }, dryRun: true }));
  assert.notEqual(call(['--internal-v1', 'scan', alias, config, 'default']).status, 0);
  // The separate existing native delete gate is not relaxed by explicit read permission.
  const refused = call(['--internal-v1', 'remove', ap]);
  assert.equal(refused.status, 0);
  assert.equal(JSON.parse(refused.stdout), false);
  for (const p of [a, b, outside, ignored]) assert.equal(readFileSync(join(p,'keep'), 'utf8'), 'preserve');
  console.log('PASS alias-root API paths, newest file, exclude semantics, skipped descendant links, and unchanged CLI/deletion guards');

  // Only on the reference/Linux lane: fill the stdout pipe so the scan can't
  // finish before our explicit root retarget. Every emitted path belongs to the
  // old root's namespace; after observed retarget the scan must report failure.
  if (process.platform === 'linux' && oracle) {
    const heavy = join(root, 'heavy');
    const redirect = join(root, 'redirect');
    mkdirSync(heavy);
    for (let i = 0; i < 1800; i++) {
      mkdirSync(join(heavy, 'fixture-' + String(i).padStart(4,'0') + '-'.repeat(170), 'node_modules'), { recursive: true });
    }
    link(heavy, redirect);
    writeFileSync(config, JSON.stringify({ profiles: { api: { description: 'test', targets: options.targets } } }));
    await new Promise((resolveDone, reject) => {
      const proc = spawn(binary, ['--internal-v1','scan',redirect,config,'default'], { stdio: ['ignore','pipe','pipe'] });
      let stdout = '', stderr = '', changed = false;
      const timer = setTimeout(() => { proc.kill(); reject(Error('read-only retarget fixture timed out')); }, 20000);
      proc.stdout.setEncoding('utf8'); proc.stderr.setEncoding('utf8');
      proc.stdout.on('data', chunk => {
        stdout += chunk;
        if (!changed && stdout.includes('\n')) {
          changed = true;
          // Change only the disposable symlink, never any target.
          unlinkSync(redirect);
          link(other, redirect);
        }
      });
      proc.stderr.on('data', chunk => { stderr += chunk });
      proc.on('error', error => { clearTimeout(timer); reject(error); });
      proc.on('close', code => {
        clearTimeout(timer);
        try {
          assert(changed && code === 1, { changed, code, stderr });
          const rows = stdout.trim().split('\n').map(line => JSON.parse(line).result.path);
          assert(rows.length > 0 && rows.length < 1800, rows.length);
          assert(rows.every(path => path.includes('fixture-')));
          assert.equal(readFileSync(join(outside,'keep'), 'utf8'), 'preserve');
          resolveDone();
        } catch (error) { reject(error); }
      });
    });
    console.log('PASS observed alias retarget aborts scan and preserves unrelated data');
  }
} finally {
  // Remove only the generated fixture tree, including its links, not their targets.
  rmSync(root, { recursive: true, force: true });
}

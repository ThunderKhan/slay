// Actual public adapter and machine/text batch acceptance. All mutation targets
// are generated here; malformed/ambiguous raw spellings use a nonexistent
// native probe, never the real executable. Practical deletion is not staging.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, linkSync, lstatSync, mkdirSync, mkdtempSync, readFileSync,
  realpathSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { basename, dirname, isAbsolute, join, parse, relative, resolve, sep } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';

const adapter = fileURLToPath(new URL('../../adapter/package.json', import.meta.url));
const require = createRequire(adapter);
const { Npkill } = await import(pathToFileURL(require.resolve('./dist/index.js')).href);
const { firstValueFrom, timeout, EMPTY, of } = require('rxjs');
const [arg, policyFlag, policy] = process.argv.slice(2);
assert(arg && policyFlag === '--policy' && ['guarded', 'practical'].includes(policy) && process.argv.length === 5);
const binary = realpathSync(resolve(arg));
assert(lstatSync(binary).isFile());
const windows = process.platform === 'win32';
const darwin = process.platform === 'darwin';
if (policy === 'practical') {
  assert(windows || darwin, 'practical acceptance is native Windows/macOS only');
  assert.equal(process.env.GITHUB_ACTIONS, 'true');
  assert.equal(process.env.RUNNER_ENVIRONMENT, 'github-hosted');
  assert.equal(process.env.RUNNER_OS, windows ? 'Windows' : 'macOS');
  assert(process.env.RUNNER_TEMP && isAbsolute(process.env.RUNNER_TEMP));
} else assert.equal(process.platform, 'linux', 'guarded acceptance is Linux only');
if (!windows) assert.notEqual(process.getuid?.(), 0, 'unprivileged fixture runner required');
const temp = realpathSync(process.env.RUNNER_TEMP || tmpdir());
assert.notEqual(dirname(temp), temp, 'never allocate from filesystem root');
const base = mkdtempSync(join(temp, 'slay-native-delete-consumer-'));
assert.equal(dirname(base), temp);
assert(lstatSync(base).isDirectory() && !lstatSync(base).isSymbolicLink());
const homeParent = join(base, 'protected-home-parent');
const home = join(homeParent, 'profile');
const oldCwd = process.cwd();
const oldEnv = Object.fromEntries(['HOME', 'USERPROFILE', 'XDG_CONFIG_HOME', 'NO_COLOR'].map(k => [k, process.env[k]]));
const readonly = [];
const once = stream => firstValueFrom(stream.pipe(timeout(20000)));
const api = new Npkill({ binary });
const nonexistent = join(base, 'never-a-native-executable');
const noDispatch = new Npkill({ binary: nonexistent });

// No target comes from argv or environment except the native binary. The
// generated home and outside sentinel are still inside base, not user data.
function contained(path) {
  const tail = relative(base, resolve(path));
  assert(tail && tail !== '..' && !tail.startsWith('..' + sep) && !isAbsolute(tail), path);
  return path;
}
function lexists(path) {
  try { lstatSync(path); return true; }
  catch (error) { if (error.code === 'ENOENT') return false; throw error; }
}
function marker(path, contents = 'untouched') {
  contained(path);
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, contents, { flag: 'wx' });
  return path;
}
function snapshot(path) {
  const st = lstatSync(path, { bigint: true });
  assert(st.isFile() && !st.isSymbolicLink(), path);
  return { dev: st.dev, ino: st.ino, mode: st.mode, mtime: st.mtimeNs,
    bytes: readFileSync(path) };
}
function preserve(path, expected) { assert.deepEqual(snapshot(path), expected, path); }
function aliasDir(target, link) {
  contained(target); contained(link);
  symlinkSync(target, link, windows ? 'junction' : 'dir');
  assert(lstatSync(link).isSymbolicLink(), link);
}
function failResult(result, absolute) {
  assert.equal(result.path, resolve(absolute));
  assert.equal(result.success, false, result);
  assert.equal(typeof result.error.message, 'string');
  assert(result.error.message.trim().length > 0, result);
}
async function successful(path) {
  contained(path);
  assert.deepEqual(await once(api.delete$(path)), { path: resolve(path), success: true });
  assert.equal(lexists(path), false, `reported success but retained fixture name: ${path}`);
}
async function rejectedOrFailed(path) {
  contained(path);
  const outcome = await once(api.delete$(path)).then(value => ({ value }), error => ({ error }));
  if ('error' in outcome) assert(outcome.error instanceof Error && outcome.error.message.length > 0);
  else failResult(outcome.value, path);
}
async function rawValidation(valid) {
  // A broken raw validator cannot start a real removal of these dangerous
  // strings: this instance points to an executable that does not exist.
  assert.equal(lexists(nonexistent), false);
  // Retain the established whole-input diagnostic on every platform,
  // including the Windows raw validator, without invoking a native process.
  for (const path of ['', '\0', '   ', '\t', '\u00a0', 'ordinary\0file']) {
    for (const opts of [{ dryRun: true }, {}]) {
      await assert.rejects(once(noDispatch.delete$(path, opts)), { message: 'Invalid path' });
    }
  }
  const raw = ['.', '..', `a${sep}..${sep}file`, `.${sep}file`, parse(base).root];
  if (windows) {
    const drive = parse(base).root.slice(0, 2);
    raw.push(`${drive}relative`, '\\relative', '/relative', '\\\\invalid-host\\share\\name',
      '\\\\?\\' + valid, '\\\\.\\NUL', 'ordinary\\\\file', 'ordinary\\',
      'ordinary/', 'file:stream', 'file.', 'file ', 'CON', 'CON.txt', 'NUL', 'COM1',
      'LPT\u00b2.log', 'a\\.slay-0123456789abcdef0123456789abcdef\\item', 'bad<name', 'bad?name', 'bad*name',
      'bad"name', 'bad\tname', 'bad\ud800name', 'x'.repeat(256));
  }
  for (const path of raw) {
    for (const opts of [{ dryRun: true }, {}]) {
      await assert.rejects(once(noDispatch.delete$(path, opts)), `raw spelling ${JSON.stringify(path)}`);
    }
  }
  assert.deepEqual(await once(noDispatch.delete$(valid, { dryRun: true })),
    { path: resolve(valid), success: true });
  if (windows) {
    for (const spelling of [valid.replaceAll('\\', '/'), valid.replace('\\', '/')]) {
      assert.deepEqual(await once(noDispatch.delete$(spelling, { dryRun: true })),
        { path: resolve(spelling), success: true });
    }
  }
}

// A denied child that can be created without elevated privileges. A native
// preflight denial must preserve this marker; it is not an injected failure.
function deniedTree(path) {
  const keep = marker(join(path, 'keep.bin'), 'must survive denial');
  const denial = join(path, 'unsupported');
  if (windows) {
    marker(denial, 'read-only fixture');
    chmodSync(denial, 0o444);
    assert.equal(lstatSync(denial).mode & 0o222, 0);
    readonly.push(denial);
  } else {
    const fifo = spawnSync('mkfifo', [contained(denial)], { encoding: 'utf8', timeout: 5000 });
    assert.ifError(fifo.error); assert.equal(fifo.status, 0, fifo.stderr);
    assert(lstatSync(denial).isFIFO(), denial);
  }
  const before = snapshot(keep);
  const deniedBefore = windows ? snapshot(denial) : lstatSync(denial, { bigint: true });
  return { keep, denial, before, deniedBefore };
}
function preserveDenied(fixture) {
  preserve(fixture.keep, fixture.before);
  if (windows) preserve(fixture.denial, fixture.deniedBefore);
  else {
    const now = lstatSync(fixture.denial, { bigint: true });
    assert(now.isFIFO());
    assert.equal(now.ino, fixture.deniedBefore.ino);
  }
}
async function explicitRoutes() {
  const caseDir = join(base, 'explicit');
  const outside = marker(join(caseDir, 'outside', 'sentinel.bin'), Buffer.from([1, 0, 255, 7]));
  const outsideBefore = snapshot(outside);
  const outsideDirectory = dirname(outside);
  const file = marker(join(caseDir, 'ordinary café-\u{10000}.txt'), 'explicit relative name');
  const fileBefore = snapshot(file);
  await rawValidation(file);
  preserve(file, fileBefore);
  process.chdir(caseDir);
  try {
    // Explicit relative input remains authorized when unambiguous.
    const relativeName = basename(file);
    assert.deepEqual(await once(noDispatch.delete$(relativeName, { dryRun: true })),
      { path: file, success: true });
    preserve(file, fileBefore);
    await successful(relativeName);
    assert.deepEqual(await once(api.delete$(relativeName)), { path: file, success: true });
    assert(!lexists(file));
  } finally { process.chdir(base); }
  assert.deepEqual(await once(api.delete$(join(caseDir, 'absent folder', 'child'))),
    { path: join(caseDir, 'absent folder', 'child'), success: true });

  const nonDirectory = marker(join(caseDir, 'ordinary-file'), 'not an ancestor');
  const leafBefore = snapshot(nonDirectory);
  failResult(await once(api.delete$(join(nonDirectory, 'impossible child'))), join(nonDirectory, 'impossible child'));
  preserve(nonDirectory, leafBefore);

  // Final alias of a directory is name-only; an alias ancestor is never
  // authorization to remove its referent's child.
  const shortcut = join(caseDir, 'shortcut');
  aliasDir(outsideDirectory, shortcut);
  failResult(await once(api.delete$(join(shortcut, basename(outside)))), join(shortcut, basename(outside)));
  preserve(outside, outsideBefore);
  assert(lexists(shortcut));
  await successful(shortcut);
  preserve(outside, outsideBefore);
  if (!windows) {
    const leafLink = join(caseDir, 'linked-file-name');
    symlinkSync(outside, leafLink);
    await successful(leafLink);
    preserve(outside, outsideBefore);
  }

  // A nested directory alias and hardlink cannot make an outside object
  // part of the explicit tree to be removed. No link target is user data.
  const tree = join(caseDir, 'explicit tree');
  const treeMarker = marker(join(tree, 'nested', 'inside.txt'), 'own fixture');
  const treeBefore = snapshot(treeMarker);
  aliasDir(outsideDirectory, join(tree, 'linked-dir'));
  const hard = join(tree, 'linked-file');
  linkSync(outside, hard);
  const links = lstatSync(outside).nlink;
  assert(links >= 2);
  if (!windows) symlinkSync(join(caseDir, 'absent referent'), join(tree, 'dangling'));
  assert.deepEqual(await once(noDispatch.delete$(tree, { dryRun: true })), { path: tree, success: true });
  preserve(treeMarker, treeBefore);
  preserve(outside, outsideBefore);
  await successful(tree);
  preserve(outside, outsideBefore);
  assert.equal(lstatSync(outside).nlink, links - 1);
  assert(!lexists(join(caseDir, 'absent referent')));

  const protectedRecovery = join(caseDir, '.slay-0123456789abcdef0123456789abcdef');
  const protectedMarker = marker(join(protectedRecovery, 'keep.txt'));
  const protectedBefore = snapshot(protectedMarker);
  await rejectedOrFailed(protectedRecovery);
  preserve(protectedMarker, protectedBefore);

  if (policy === 'practical') {
    // HOME is a generated path, never the user's actual home. Explicit home
    // and its generated parent are protected, while a normal child is usable.
    const homeMarker = marker(join(home, 'preserve.txt'));
    const homeBefore = snapshot(homeMarker);
    failResult(await once(api.delete$(home)), home);
    failResult(await once(api.delete$(homeParent)), homeParent);
    preserve(homeMarker, homeBefore);
    const allowed = join(home, 'project', 'node_modules');
    marker(join(allowed, 'cache.txt'), 'disposable cache');
    await successful(allowed);
    preserve(homeMarker, homeBefore);
  }

  const denied = join(caseDir, 'denied tree');
  const blocked = deniedTree(denied);
  failResult(await once(api.delete$(denied)), denied);
  preserveDenied(blocked);

  // Constructor extensions do not dispatch a foreign remover or bypass the
  // native guard. A simulation can still return its one explicit path.
  const injectedPath = marker(join(caseDir, 'injected.txt'));
  const injectedBefore = snapshot(injectedPath);
  let injectedCalls = 0;
  const fileService = { isValidRootFolder: () => ({ isValid: true }), listDir: () => EMPTY,
    isDangerous: () => ({ isSensitive: false }), stopScan: () => {}, getSize: () => of(0),
    getRecentModificationInDir: async () => null,
    delete: async () => { injectedCalls++; return true; } };
  const worker = { getSize: () => { injectedCalls++; } };
  for (const services of [{ fileService }, { fileWorkerService: worker }]) {
    const injected = new Npkill({ binary, ...services });
    assert.deepEqual(await once(injected.delete$(injectedPath, { dryRun: true })),
      { path: injectedPath, success: true });
    const refused = await once(injected.delete$(injectedPath));
    failResult(refused, injectedPath);
    assert.equal(refused.error.code, 'ENOTSUP');
  }
  assert.equal(injectedCalls, 0);
  preserve(injectedPath, injectedBefore);
  preserve(outside, outsideBefore);
  console.log('PASS public native explicit deletion, raw refusal, dry-run without dispatch, name-only links, protected/denied paths, injected service refusal');
}

function batchFixture(label) {
  const caseDir = join(base, label);
  const root = join(caseDir, 'workspace');
  const good = join(root, 'alpha project', 'node_modules');
  const bad = join(root, 'beta project', 'node_modules');
  const goodMarker = marker(join(good, 'inside.txt'), 'selected ordinary');
  const denied = deniedTree(bad);
  const excluded = marker(join(root, 'excluded', 'node_modules', 'keep.txt'), 'explicitly excluded');
  const nonTarget = marker(join(root, 'alpha project', 'ordinary', 'keep.txt'), 'not a target');
  const outside = marker(join(caseDir, 'outside', 'node_modules', 'keep.txt'), 'outside scan root');
  return { caseDir, root, good, bad, goodMarker, goodBefore: snapshot(goodMarker), denied,
    keep: [excluded, nonTarget, outside].map(path => [path, snapshot(path)]) };
}
function run(fixture, flags, answer = '') {
  contained(fixture.root);
  const args = ['-d', fixture.root, '-t', 'node_modules', '-E', 'excluded',
    '--include-sensitive', '--no-stats', '-s', 'path', ...flags];
  const result = spawnSync(binary, args, { cwd: fixture.caseDir, input: answer,
    env: process.env, encoding: 'utf8', timeout: 30000, windowsHide: true, maxBuffer: 1024 * 1024 });
  assert.ifError(result.error);
  assert.equal(result.signal, null, result);
  assert(!result.stdout.includes('\x1b') && !result.stderr.includes('\x1b'), result);
  return result;
}
function machineRows(result, fixture, mode, deletion) {
  assert.equal(result.status, deletion ? 1 : 0, result);
  let rows;
  if (mode === '--json') {
    const parsed = JSON.parse(result.stdout);
    assert.equal(parsed.version, 1);
    assert.equal(parsed.meta.resultsCount, 2);
    rows = parsed.results;
  } else {
    const records = result.stdout.trim().split('\n').map(line => JSON.parse(line));
    assert(records.every(record => record.version === 1 && record.result));
    rows = records.map(record => record.result);
  }
  assert.equal(rows.length, 2, rows);
  assert.deepEqual(rows.map(row => resolve(row.path)).sort(), [fixture.good, fixture.bad].sort());
  for (const row of rows) {
    assert.equal(row.size, null);
    assert.equal(row.projectModificationTime, null);
    if (!deletion) assert.equal('deletion' in row, false);
    else if (resolve(row.path) === fixture.good) assert.deepEqual(row.deletion, { success: true });
    else assert.deepEqual(row.deletion, { success: false, error: 'Removal refused or incomplete' });
  }
}
function preserveBatch(fixture, preview) {
  if (preview) preserve(fixture.goodMarker, fixture.goodBefore);
  else assert.equal(lexists(fixture.good), false, 'successful candidate must actually disappear');
  preserveDenied(fixture.denied);
  for (const [path, expected] of fixture.keep) preserve(path, expected);
}
function machineBatch(mode) {
  const fixture = batchFixture('machine-' + mode.slice(2));
  machineRows(run(fixture, [mode]), fixture, mode, false);
  // Supplying yes on stdin is not machine confirmation.
  const unapproved = run(fixture, [mode, '-D'], 'yes\n');
  assert.equal(unapproved.status, 1, unapproved);
  assert.equal(unapproved.stdout.trim(), '');
  assert.equal(JSON.parse(unapproved.stderr).error, true);
  preserveBatch(fixture, true);
  machineRows(run(fixture, [mode, '-D', '-y', '--dry-run']), fixture, mode, true);
  preserveBatch(fixture, true);
  machineRows(run(fixture, [mode, '-D', '-y']), fixture, mode, true);
  preserveBatch(fixture, false);
}
function textBatch() {
  const fixture = batchFixture('text-batch');
  const cancelled = run(fixture, ['-D'], 'n\n');
  assert.equal(cancelled.status, 0, cancelled);
  assert.match(cancelled.stdout, /Cancelled/);
  preserveBatch(fixture, true);
  const preview = run(fixture, ['-D', '-y', '--dry-run']);
  assert.equal(preview.status, 1, preview);
  assert.match(preview.stdout, /would delete 1 folder, 1 failed/i);
  preserveBatch(fixture, true);
  const actual = run(fixture, ['-D', '-y']);
  assert.equal(actual.status, 1, actual);
  assert.match(actual.stdout, /deleted 1 folder, 1 failed/i);
  assert.match(actual.stderr, /Failed:/);
  if (policy === 'practical') {
    const output = actual.stdout + actual.stderr;
    assert.match(output, /Path-based deletion: no guaranteed recovery\./);
    assert.match(output, /Failure may leave partial changes\./);
  }
  preserveBatch(fixture, false);
}
try {
  mkdirSync(home, { recursive: true });
  Object.assign(process.env, { HOME: home, USERPROFILE: home, XDG_CONFIG_HOME: home, NO_COLOR: '1' });
  process.chdir(base);
  await explicitRoutes();
  machineBatch('--json');
  machineBatch('--json-stream');
  textBatch();
  console.log(`PASS ${policy} native machine/text mixed outcomes: correct 1 success/1 failure, explicit approval, nonmutating preview, excluded/unselected/outside data intact`);
} finally {
  process.chdir(oldCwd);
  for (const [key, value] of Object.entries(oldEnv)) {
    if (value === undefined) delete process.env[key]; else process.env[key] = value;
  }
  // Restore only attributes of generated denial fixtures so the runner can
  // tear down its own sandbox. No test cleanup targets outside base.
  for (const path of readonly) if (lexists(path)) chmodSync(contained(path), 0o666);
  rmSync(base, { recursive: true, force: true });
}

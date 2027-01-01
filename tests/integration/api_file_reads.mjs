// Public read-only API parity against regular files, including zero allocations.
import assert from 'node:assert/strict';
import { chmodSync, lstatSync, mkdtempSync, mkdirSync, readFileSync, readdirSync, readlinkSync, rmSync, symlinkSync, utimesSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { basename, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';

export async function verifyFileReads(api, once, parent) {
  const root = join(parent, 'direct reads');
  mkdirSync(root);
  assert.equal(await once(api.getNewestFile$(root)), null); // a valid empty directory, not a failed read
  for (const [name, data] of [
    ['empty.txt', Buffer.alloc(0)],
    ['tiny.txt', Buffer.from('x')],
    ['dense ü.txt', Buffer.alloc(81921, 42)],
  ]) {
    const file = join(root, name);
    writeFileSync(file, data, { flag: 'wx' });
    const before = lstatSync(file);
    const expected = typeof before.blocks === 'number' ? before.blocks * 512 : before.size;

    assert.deepEqual(await once(api.getSize$(file)), { size: expected }, name);
    await assert.rejects(async () => once(api.getNewestFile$(file)),
      /ENOTDIR|NotDir|not a directory/i, name);
    const after = lstatSync(file);
    assert.deepEqual(readFileSync(file), data);
    assert.equal(after.mtimeMs, before.mtimeMs);
    assert.equal(after.ino, before.ino);
  }
  const missing = join(root, 'uncreated.txt');
  for (const method of ['getSize$', 'getNewestFile$']) {
    await assert.rejects(async () => once(api[method](missing)),
      /ENOENT|NotFound|no such file|blood failure: std\.sys\.IoError/i, method);
  }
  // The public API uses Date precision and the first entry in depth-first
  // directory order for a tie, not the spelling of the complete path. "a"
  // sorts before "a-fallback"; a flat pathname sort would compare '/' to '-'.
  const ties = join(root, 'ties');
  const nested = join(ties, 'a', 'chosen.txt');
  const later = join(ties, 'a-fallback.txt');
  mkdirSync(join(ties, 'a'), { recursive: true });
  writeFileSync(later, 'unchanged');
  writeFileSync(nested, 'unchanged');
  for (const file of [later, nested]) utimesSync(file, 1700000000.1238, 1700000000.1238);
  const expected = lstatSync(nested).mtime.getTime();
  assert.equal(expected, lstatSync(later).mtime.getTime());
  assert.deepEqual(await once(api.getNewestFile$(ties)), {
    name: 'chosen.txt', path: nested, modificationTime: expected,
  });
  for (const file of [later, nested]) assert.equal(readFileSync(file, 'utf8'), 'unchanged');
  // Unreadable descendants do not invalidate accessible siblings; an
  // unreadable explicitly requested root is still an error, never empty.
  if (process.platform !== 'win32' && process.getuid?.() !== 0) {
    const denied = join(ties, 'denied');
    mkdirSync(denied);
    const privateFile = join(denied, 'newer.txt');
    writeFileSync(privateFile, 'preserve');
    chmodSync(denied, 0);
    try {
      assert.deepEqual(await once(api.getNewestFile$(ties)), {
        name: 'chosen.txt', path: nested, modificationTime: expected,
      });
      await assert.rejects(async () => once(api.getNewestFile$(denied)));
      chmodSync(denied, 0o400);
      await assert.rejects(async () => once(api.getNewestFile$(denied)));
    } finally { chmodSync(denied, 0o700); }
    assert.equal(readFileSync(privateFile, 'utf8'), 'preserve');
  }
  // Pinned npkill uses actual platform readdir order, then a stable Date
  // sort, not JS UTF-16 string sort. POSIX libuv sorts names; Windows keeps
  // filesystem enumeration order. Check mixed case, non-BMP/PUA, nested
  // branch vs file order and multiple directory enumeration batches.
  const file = name => ({ name });
  const dir = (name, files) => ({ name, files });
  const cases = [
    [file('\ue000-file.txt'), file('\u{10000}-file.txt')],
    [file('\ufffd-file.txt'), file('\u{1f600}-file.txt')],
    [file('a-file.txt'), file('B-file.txt'), file('z-file.txt')],
    [file('\u00e9-file.txt'), file('Z-file.txt'), file('\u00c5-file.txt')],
    [dir('a-branch', ['z.txt', 'A.txt']), file('B-file.txt')],
    [dir('\ue000', ['nested.txt']), dir('\u{10000}', ['nested.txt'])],
    [dir('a', ['chosen.txt']), file('a-fallback.txt')],
  ];
  const fixtures = cases.flatMap(entries => [entries, [...entries].reverse()]);
  fixtures.push(Array.from({ length: 180 }, (_, i) =>
    file(`${String(i).padStart(4, '0')}-${'x'.repeat(100)}.txt`)).reverse());
  const orderedFiles = folder => readdirSync(folder, { withFileTypes: true }).flatMap(entry => {
    const path = join(folder, entry.name);
    return entry.isDirectory() ? orderedFiles(path) : [path];
  });
  for (const [i, entries] of fixtures.entries()) {
    const folder = join(root, `directory-order-tie-${i}`);
    mkdirSync(folder);
    const files = [];
    for (const entry of entries) {
      const path = join(folder, entry.name);
      if (entry.files) {
        mkdirSync(path);
        for (const name of entry.files) files.push(join(path, name));
      } else files.push(path);
    }
    for (const path of files) {
      writeFileSync(path, 'order sentinel', { flag: 'wx' });
      utimesSync(path, 1700000000.1238, 1700000000.1238);
    }
    const order = orderedFiles(folder);
    assert.deepEqual(new Set(order), new Set(files));
    const chosen = order[0];
    const modificationTime = lstatSync(chosen).mtime.getTime();
    assert(files.every(path => lstatSync(path).mtime.getTime() === modificationTime));
    const expected = { name: basename(chosen), path: chosen, modificationTime };
    for (let attempt = 0; attempt < 2; attempt++) {
      assert.deepEqual(await once(api.getNewestFile$(folder)), expected, `Directory order tie ${i}`);
    }
    // The strictly later timestamp must still win over the first file in
    // enumeration order, including when the later file is in another branch.
    if (i === 8 || i === 10) {
      const later = order[order.length - 1];
      utimesSync(later, 1700000001, 1700000001);
      assert.deepEqual(await once(api.getNewestFile$(folder)), {
        name: basename(later), path: later, modificationTime: 1700000001000,
      });
    }
    for (const path of files) assert.equal(readFileSync(path, 'utf8'), 'order sentinel');
  }
  await verifyLinkSizes(api, once, parent);
}

// A whitespace-only relative name can be a real filesystem object. Empty
// input and NUL must still be rejected by the adapter, and deletion keeps
// its stricter policy. All paths are freshly generated beneath this parent.
export async function verifyRelativeReadPaths(api, once, toArray, parent, adapter = false) {
  const root = join(parent, 'relative reads');
  mkdirSync(root);
  const files = join(root, 'ordinary files');
  mkdirSync(files);
  // Win32 rejects or normalizes trailing ASCII spaces / tab; NBSP is a valid
  // filename there as well as on POSIX and exercises String.trim() in JS.
  const names = process.platform === 'win32' ? ['\u00a0'] : ['   ', '\t', '\u00a0'];
  const cwd = process.cwd();
  try {
    process.chdir(root);
    for (const name of names) {
      const dir = join(process.cwd(), name);
      const target = join(dir, 'project', 'node_modules');
      const marker = join(target, 'sentinel.txt');
      const newest = join(dir, 'newest.txt');
      mkdirSync(target, { recursive: true });
      writeFileSync(marker, 'preserve', { flag: 'wx' });
      writeFileSync(newest, 'newest source', { flag: 'wx' });
      utimesSync(marker, 1600000000, 1600000000);
      utimesSync(newest, 1700000000, 1700000000);
      const stat = lstatSync(newest);
      assert.deepEqual(api.validateRoot(name), { isValid: true }, JSON.stringify(name));
      assert.deepEqual(await once(api.startScan$(name, {
        targets: ['node_modules'], performRiskAnalysis: false,
      }).pipe(toArray())), [{ path: target }]);
      assert.deepEqual(await once(api.getSize$(name)), await once(api.getSize$(dir)));
      assert.deepEqual(await once(api.getNewestFile$(name)), {
        name: 'newest.txt', path: newest, modificationTime: stat.mtime.getTime(),
      });
      if (adapter) await assert.rejects(once(api.delete$(name, { dryRun: true })), /Invalid path/);
      assert.equal(readFileSync(marker, 'utf8'), 'preserve');
      assert.equal(readFileSync(newest, 'utf8'), 'newest source');
      assert.equal(lstatSync(newest).mtimeMs, stat.mtimeMs);
      assert.equal(lstatSync(newest).ino, stat.ino);
    }
    process.chdir(files);
    for (const name of names) {
      const file = join(process.cwd(), name);
      writeFileSync(file, 'unchanged file', { flag: 'wx' });
      const stat = lstatSync(file);
      assert.deepEqual(await once(api.getSize$(name)), await once(api.getSize$(file)));
      assert.equal(api.validateRoot(name).isValid, false);
      assert.equal(readFileSync(file, 'utf8'), 'unchanged file');
      assert.equal(lstatSync(file).ino, stat.ino);
      assert.equal(lstatSync(file).mtimeMs, stat.mtimeMs);
    }
    if (adapter) {
      for (const name of ['', '\0', ' \0']) {
        assert.equal(api.validateRoot(name).isValid, false);
        await assert.rejects(once(api.startScan$(name, { targets: ['node_modules'] })), /Invalid path/);
        await assert.rejects(once(api.getSize$(name)), /Invalid path/);
        await assert.rejects(once(api.getNewestFile$(name)), /Invalid path/);
        await assert.rejects(once(api.delete$(name, { dryRun: true })), /Invalid path/);
      }
    }
  } finally { process.chdir(cwd); }
}

// The requested link is the object being measured, never its referent.
async function verifyLinkSizes(api, once, parent) {
  const root = join(parent, 'link sizes');
  mkdirSync(root);
  const file = join(root, 'referent.txt');
  const body = Buffer.alloc(98304, 7);
  writeFileSync(file, body, { flag: 'wx' });
  const dir = join(root, 'referent directory');
  mkdirSync(dir);
  const sentinel = join(dir, 'keep.txt');
  writeFileSync(sentinel, body, { flag: 'wx' });
  const dangling = process.platform === 'win32'
    ? join(root, 'absent.txt')
    : join(root, 'missing'.repeat(16), 'x'.repeat(160), 'y'.repeat(160), 'z'.repeat(160), 'absent.txt');
  const cases = [
    ['file link', file, 'file'],
    ['broken link', dangling, 'file'],
    ['directory link', dir, 'dir'],
  ];
  if (process.platform === 'win32') cases.push(['junction', dir, 'junction']);
  for (const [name, target, type] of cases) {
    const link = join(root, name);
    try {
      symlinkSync(target, link, type);
    } catch (error) {
      // Windows can deny symbolic-link creation without developer mode or
      // SeCreateSymbolicLinkPrivilege. A junction needs neither.
      if (process.platform === 'win32' && type !== 'junction' &&
          ['EPERM', 'EACCES', 'ENOTSUP'].includes(error.code)) {
        console.log(`SKIP ${name}: ${error.code}`);
        continue;
      }
      throw error;
    }
    const before = lstatSync(link);
    assert.equal(before.isSymbolicLink(), true, name);
    const destination = readlinkSync(link);
    const expected = typeof before.blocks === 'number' ? before.blocks * 512 : before.size;
    assert.deepEqual(await once(api.getSize$(link)), { size: expected }, name);
    assert.equal(lstatSync(link).isSymbolicLink(), true);
    assert.equal(readlinkSync(link), destination);
  }
  assert.deepEqual(readFileSync(file), body);
  assert.deepEqual(readFileSync(sentinel), body);
}

// Exercise the pinned public API and native bridge without needing the Slay
// package to be built in the reference CI job. native_consumer uses the same
// fixture through the built adapter's actual public interface on each OS.
async function compare(binary, reference) {
  const require = createRequire(join(reference, 'package.json'));
  const { Npkill } = await import(pathToFileURL(join(reference, 'lib/index.js')).href);
  const { firstValueFrom, timeout } = require('rxjs');
  const once = stream => firstValueFrom(stream.pipe(timeout(15000)));
  const root = mkdtempSync(join(process.env.RUNNER_TEMP || tmpdir(), 'slay-file-api-'));
  try {
    const referenceRoot = join(root, 'reference');
    const nativeRoot = join(root, 'native');
    mkdirSync(referenceRoot);
    mkdirSync(nativeRoot);
    await verifyFileReads(new Npkill(), once, referenceRoot);
    function native(operation, path) {
      const result = spawnSync(binary, ['--internal-v1', operation, path], {
        encoding: 'utf8', timeout: 15000,
      });
      if (result.error) throw result.error;
      if (result.status !== 0) throw Error(result.stderr || 'Native read failed');
      return JSON.parse(result.stdout);
    }
    await verifyFileReads({
      getSize$: async path => ({ size: native('size', path) }),
      getNewestFile$: async path => {
        const value = native('newest', path);
        return value && { ...value, name: basename(value.path) };
      },
    }, promise => promise, nativeRoot);
    console.log('PASS read-only API: file/link allocation, empty/newest, ASCII/Unicode time ties, access errors and nonmutation');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await compare(resolve(process.argv[2]), resolve(process.argv[3]));
}

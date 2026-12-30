// Public read-only API parity against regular files, including zero allocations.
import assert from 'node:assert/strict';
import { chmodSync, lstatSync, mkdtempSync, mkdirSync, readFileSync, readlinkSync, rmSync, symlinkSync, utimesSync, writeFileSync } from 'node:fs';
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
  await verifyLinkSizes(api, once, parent);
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
    console.log('PASS read-only API: file/link allocation, empty/newest, time ties, access errors and nonmutation');
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await compare(resolve(process.argv[2]), resolve(process.argv[3]));
}

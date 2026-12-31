// Diagnostic only: compare Windows filesystem enumeration API order before
// changing the native newest-file implementation. No removal is invoked.
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, readdirSync, lstatSync, utimesSync, rmSync } from 'node:fs';
import { readdir } from 'node:fs/promises';
import { join, basename, relative, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

assert.equal(process.platform, 'win32');
const [binary, reference, probe] = process.argv.slice(2).map(path => resolve(path));
const require = createRequire(join(reference, 'package.json'));
const { Npkill } = await import(pathToFileURL(join(reference, 'lib/index.js')).href);
const { firstValueFrom, timeout } = require('rxjs');
const api = new Npkill();
const root = mkdtempSync(join(process.env.RUNNER_TEMP, 'slay-order-'));
let nativeDifferences = 0;
function read(exe, args) {
  const result = spawnSync(exe, args, { encoding: 'utf8', timeout: 15000, windowsHide: true });
  assert.ifError(result.error);
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stderr, '');
  return JSON.parse(result.stdout);
}
async function verify(folder, label, entries) {
  mkdirSync(folder);
  const files = [];
  for (const entry of entries) {
    const path = join(folder, entry.name);
    if (entry.files) {
      mkdirSync(path);
      for (const name of entry.files) files.push(join(path, name));
    } else files.push(path);
  }
  for (const file of files) {
    writeFileSync(file, 'unchanged', { flag: 'wx' });
    utimesSync(file, 1700000000.1238, 1700000000.1238);
  }
  const orders = [];
  const leaves = [];
  async function walk(base) {
    const items = await readdir(base, { withFileTypes: true });
    const asyncNames = items.map(item => item.name);
    const syncNames = readdirSync(base);
    const raw = read(probe, [base]);
    assert.deepEqual(syncNames, asyncNames, 'Node sync/async order');
    assert.deepEqual(raw, asyncNames, 'Blood raw/Node order');
    orders.push({ directory: relative(folder, base) || '.', count: raw.length,
      first: raw.slice(0, 4), last: raw.slice(-3) });
    for (const item of items) {
      const path = join(base, item.name);
      if (item.isDirectory()) await walk(path);
      else if (item.isFile()) leaves.push(path);
    }
  }
  await walk(folder);
  assert.equal(leaves.length, files.length);
  const modificationTime = lstatSync(leaves[0]).mtime.getTime();
  assert(files.every(path => lstatSync(path).mtime.getTime() === modificationTime));
  const expected = { name: basename(leaves[0]), path: leaves[0], modificationTime };
  const pinned = await firstValueFrom(api.getNewestFile$(folder).pipe(timeout(30000)));
  assert.deepEqual(pinned, expected, `pinned first DFS leaf ${label}`);
  const native = read(binary, ['--internal-v1', 'newest', folder]);
  if (native.path !== pinned.path || native.modificationTime !== modificationTime) nativeDifferences++;
  console.log(JSON.stringify({ label, orders, reference: relative(folder, pinned.path),
    baseline: relative(folder, native.path), modificationTime }));
  for (const file of files) assert.equal(readFileSync(file, 'utf8'), 'unchanged');
}
const file = name => ({ name });
const dir = (name, files) => ({ name, files });
try {
  const cases = [
    [file('\ue000-file.txt'), file('\u{10000}-file.txt')],
    [file('\ufffd-file.txt'), file('\u{1f600}-file.txt')],
    [file('a-file.txt'), file('B-file.txt'), file('z-file.txt')],
    [file('\u00e9-file.txt'), file('Z-file.txt'), file('\u00c5-file.txt')],
    [dir('a-branch', ['z.txt', 'A.txt']), file('B-file.txt')],
    [dir('\ue000', ['nested.txt']), dir('\u{10000}', ['nested.txt'])],
    [dir('a', ['chosen.txt']), file('a-fallback.txt')],
  ];
  for (const [idx, items] of cases.entries()) {
    await verify(join(root, `forward-${idx}`), `forward-${idx}`, items);
    await verify(join(root, `reverse-${idx}`), `reverse-${idx}`, [...items].reverse());
  }
  const wide = Array.from({ length: 180 }, (_, i) =>
    file(`${String(i).padStart(4, '0')}-${'x'.repeat(100)}.txt`)).reverse();
  await verify(join(root, 'multiple-batches'), 'multiple-batches', wide);
  console.log(`PASS 15 Windows pinned/Blood raw order fixtures; native baseline divergences: ${nativeDifferences}`);
} finally { rmSync(root, { recursive: true, force: true }); }

import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync, utimesSync, lstatSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { checkServices } from './adapter_services.mjs';
import { verifyFileReads } from './api_file_reads.mjs';

// Require against the consumer's locked adapter package, not global dependencies.
const adapter = fileURLToPath(new URL('../../adapter/package.json', import.meta.url));
const require = createRequire(adapter);
const { Npkill } = await import(pathToFileURL(require.resolve('./dist/index.js')).href);
const { firstValueFrom, toArray, timeout } = require('rxjs');
const api = new Npkill({ binary: resolve(process.argv[2]) });
const once = stream => firstValueFrom(stream.pipe(timeout(15000)));
const root = mkdtempSync(join(process.env.RUNNER_TEMP || tmpdir(), 'slay-api-'));
try {
  const project = join(root, 'project');
  const target = join(project, 'node_modules');
  const source = join(project, 'index.js');
  mkdirSync(target, { recursive: true });
  const marker = join(target, 'keep');
  writeFileSync(marker, Buffer.alloc(81920, 42));
  writeFileSync(source, 'newest source');
  utimesSync(source, 1700000000, 1700000000);
  assert.equal(api.validateRoot(project).isValid, true);
  const rows = await once(api.startScan$(root, { targets: ['node_modules'] }).pipe(toArray()));
  assert.equal(rows.length, 1);
  assert.equal(resolve(rows[0].path), target);
  const size = await once(api.getSize$(target));
  const stat = lstatSync(marker);
  assert.equal(size.size, stat.blocks >= 0 ? stat.blocks * 512 : stat.size);
  const newest = await once(api.getNewestFile$(project));
  assert.equal(resolve(newest.path), source);
  assert.equal(newest.modificationTime, 1700000000000);
  assert.equal(newest.name, 'index.js');
  assert.deepEqual(await once(api.delete$(target, { dryRun: true })), { path: target, success: true });
  assert.equal(readFileSync(marker).every(byte => byte === 42), true);
  await verifyFileReads(api, once, root);
  process.env.SLAY_BIN = resolve(process.argv[2]);
  await checkServices(Npkill, { firstValueFrom, timeout, toArray }, root);
  console.log('PASS native Node consumer scan, size, newest, and adapter-only dry run');
} finally {
  // The fixture root is generated here; the consumer is never given a live removal.
  rmSync(root, { recursive: true, force: true });
}

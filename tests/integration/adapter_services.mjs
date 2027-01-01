// Run the same public constructor probes with checked-in Slay and pinned npkill.
// All hooks below are counters or read-only fixture reporters; none removes a path.
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export async function checkServices(Npkill, ops, parent, reference = false) {
  const { firstValueFrom, timeout, toArray } = ops;
  const once = stream => firstValueFrom(stream.pipe(timeout(5000)));
  const root = join(parent, reference ? 'reference-hooks' : 'slay-hooks');
  const target = join(root, 'node_modules');
  mkdirSync(target, { recursive: true });
  const marker = join(target, 'sentinel');
  writeFileSync(marker, 'intact', { flag: 'wx' });
  const untouched = new Proxy({}, { get() { throw Error('unused hook was consulted'); },
    set() { throw Error('injected pool counters were synthesized'); } });
  let starts = 0, sizes = 0, stops = 0, cancels = 0;
  const fileWorkerService = {
    getSize(stream, path) {
      sizes++; assert.equal(path, target);
      queueMicrotask(() => { stream.next(37); stream.complete(); });
    },
    startScan(stream, options) {
      starts++; assert.equal(options.rootPath, root);
      queueMicrotask(() => { stream.next(target); stream.complete(); });
    },
    cancelScan() { cancels++; }, stopScan() { stops++; }
  };
  const api = new Npkill({ fileWorkerService, searchStatus: untouched,
    profilesService: untouched, streamService: untouched });
  const size = api.getSize$(target);
  assert.equal(sizes, 0);
  assert.deepEqual(await once(size), { size: 37 });
  assert.equal(sizes, 1);
  const scan = api.startScan$(root, { targets: ['node_modules'], performRiskAnalysis: false }).pipe(toArray());
  if (reference) {
    assert.deepEqual(await once(scan), [{ path: target }]);
    assert.equal(starts, 1); assert.equal(cancels, 1);
    api.stopScan(); assert.equal(stops, 1);
  } else {
    await assert.rejects(once(scan), /custom fileWorkerService\.startScan.*unsupported/i);
    assert.equal(starts, 0); assert.equal(cancels, 0);
    assert.throws(() => new Npkill({ searchStatus: untouched }), /worker-pool counters/);
    const sizeOnly = new Npkill({ fileWorkerService: { getSize: fileWorkerService.getSize } });
    assert.deepEqual(await once(sizeOnly.startScan$(root, { targets: ['node_modules'], performRiskAnalysis: false }).pipe(toArray())), [{ path: target }]);
    assert.equal((await once(api.delete$(target))).error.code, 'ENOTSUP');
    const spelled = [root + '/sub/../node_modules', root + '/./node_modules'];
    if (process.platform === 'win32') spelled.push(root + '\\sub\\../node_modules');
    for (const path of spelled) {
      await assert.rejects(once(api.delete$(path, { dryRun: true })), /dot path components/);
    }
    assert.deepEqual(await once(api.delete$(target, { dryRun: true })), { path: target, success: true });
  }
  assert.deepEqual(await once(api.delete$(target, { dryRun: true })), { path: target, success: true });
  assert.equal(readFileSync(marker, 'utf8'), 'intact');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const root = mkdtempSync(join(tmpdir(),'slay-service-check-'));
  try {
    process.env.SLAY_BIN = resolve(process.argv[2]);
    const adapter = fileURLToPath(new URL('../../adapter/package.json',import.meta.url));
    const req = createRequire(adapter);
    const { Npkill } = await import(pathToFileURL(req.resolve('./dist/index.js')).href);
    await checkServices(Npkill, req('rxjs'), root);
    if (process.argv[3]) {
      const reference = resolve(process.argv[3]);
      const req = createRequire(join(reference, 'package.json'));
      const { Npkill } = await import(pathToFileURL(join(reference, 'lib/index.js')).href);
      await checkServices(Npkill, req('rxjs'), root, true);
    }
    console.log('PASS public size hook, cold subscription, stored-only services, scan boundaries and preserved marker');
  } finally { rmSync(root, { recursive: true, force: true }); }
}

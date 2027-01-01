// Native opt-in rehearsal. Installs the checkout's actual npm tarball into a
// new temporary prefix. No npm publication, repository-global install, home
// setup, profile updates, real project scans, or cleanup operations.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const repo = path.resolve(__dirname, '../..');
const win = process.platform === 'win32';
// Native realpath resolves Windows DOS short names and NTFS aliases to the
// actual physical spelling. JS realpath can leave RUNNER~1 vs runneradmin.
const realpath = fs.realpathSync.native;
const root = realpath(fs.mkdtempSync(path.join(os.tmpdir(), 'slay npm native ')));
const home = path.join(root, 'user home');
const prefix = path.join(home, 'user prefix');
const cwd = path.join(root, 'unrelated working directory');
const bin = win ? prefix : path.join(prefix, 'bin');
const target = path.join(cwd, 'demo', 'node_modules');
const marker = path.join(target, 'keep.txt');
const name = '@thunderkhan/slay';
const baseEnv = Object.fromEntries(Object.entries(process.env).filter(([key])=>
  !['npm_config_prefix','npm_config_cache','npm_config_userconfig','npm_config_audit','npm_config_fund','npm_config_update_notifier','home','userprofile','localappdata','appdata'].includes(key.toLowerCase())));
const env = { ...baseEnv, HOME: home, USERPROFILE: home, npm_config_cache: path.join(root, 'cache'),
  NPM_CONFIG_PREFIX: prefix, npm_config_prefix: prefix, npm_config_userconfig: path.join(root, 'npmrc'),
  npm_config_audit: 'false', npm_config_fund: 'false', npm_config_update_notifier: 'false' };
if (win) {
  env.LOCALAPPDATA = path.join(home, 'Local');
  env.APPDATA = path.join(home, 'Roaming');
}
// Windows environments are case insensitive: do not leave two path spellings
// for child_process to choose between.
const pathKey = Object.keys(env).find(k => k.toLowerCase() === 'path') || 'PATH';
env[pathKey] = bin + path.delimiter + (env[pathKey] || '');

function exec(file, argv, work = cwd, options = {}) {
  const result = spawnSync(file, argv, { cwd: work, env, shell: false, encoding: 'utf8',
    maxBuffer: 16 * 1024 * 1024, timeout: 1_200_000, ...options });
  if (result.error) throw result.error;
  assert.equal(result.status, 0, JSON.stringify({ argv, status: result.status, stdout: result.stdout, stderr: result.stderr }));
  return result.stdout.trim();
}
function npm(argv, work) {
  if (!win) return exec('npm', argv, work);
  return exec(process.execPath, [path.join(path.dirname(process.execPath), 'node_modules', 'npm', 'bin', 'npm-cli.js'), ...argv], work);
}
const scan = ['-d', '.', '-t', 'node_modules', '--no-stats', '--include-sensitive', '--json'];
function checkScan(raw) {
  const data = JSON.parse(raw);
  assert.equal(data.version, 1);
  assert.equal(data.results.length, 1);
  assert.equal(realpath(data.results[0].path), realpath(target));
  assert(!Object.hasOwn(data.results[0], 'deletion'));
  assert.equal(fs.readFileSync(marker, 'utf8'), 'scan-only sentinel');
}
try {
  for (const dir of [prefix, home, target, ...(win ? [env.APPDATA, env.LOCALAPPDATA] : [])]) fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(marker, 'scan-only sentinel');
  fs.writeFileSync(path.join(prefix, 'unrelated.txt'), 'not package-owned');
  const pack = JSON.parse(npm(['pack', '--ignore-scripts', '--json', '--pack-destination', root], repo));
  assert.equal(pack.length, 1);
  const archive = path.join(root, pack[0].filename);
  assert.equal(path.dirname(archive), root);
  // The local tarball exercises npm exec resolution and the real explicit
  // command without fetching main before the candidate is integrated. Neither
  // the source launcher nor the generated native package uses install hooks.
  assert.equal(pack[0].name, '@thunderkhan/slay-installer');
  npm(['exec', '--yes', '--ignore-scripts', '--offline', '--package='+archive, '--', 'slay-install', 'install']);
  const pkg = path.join(prefix, ...(win ? [] : ['lib']), 'node_modules', '@thunderkhan', 'slay');
  assert(fs.statSync(path.join(pkg, '.slay-native', 'verified.json')).isFile());
  if (win) {
    assert(fs.statSync(path.join(bin, 'slay.cmd')).isFile());
    assert(fs.statSync(path.join(bin, 'slay.ps1')).isFile());
    // Only literal flags/commands go into these strings. Temporary fixture
    // names never enter a shell command and the CWD contains no program.
    assert.equal(exec('cmd.exe', ['/d', '/c', 'slay --version']), 'v0.1.0');
    checkScan(exec('cmd.exe', ['/d', '/c', 'slay ' + scan.join(' ')]));
    // The runner starts this Node process from pwsh. Its PSModulePath is
    // specific to PS7; a separately started Windows PowerShell 5.1 must get
    // the normal installed module path. Keep the actual installer and the PS7
    // consumer checks on the inherited environment to exercise interoperability.
    const winpsEnv = Object.fromEntries(Object.entries(env).filter(([key]) => key.toLowerCase() !== 'psmodulepath'));
    const pre = "$ErrorActionPreference='Stop'; ";
    for (const [shell, shellEnv] of [['powershell.exe', winpsEnv], ['pwsh.exe', env]]) {
      const ps = (script, suffix = '') => exec(shell,
        ['-NoLogo', '-NoProfile', '-NonInteractive', '-Command', pre+script+suffix], cwd, { env: shellEnv });
      const resolved = ps('(Get-Command slay -ErrorAction Stop).Path');
      assert.equal(realpath(resolved).toLowerCase(),
        realpath(path.join(bin, 'slay.ps1')).toLowerCase());
      assert.equal(ps('slay --version', '; exit $LASTEXITCODE'), 'v0.1.0');
      checkScan(ps('slay ' + scan.join(' '), '; exit $LASTEXITCODE'));
    }
  } else {
    assert.equal(fs.realpathSync(path.join(bin, 'slay')), fs.realpathSync(path.join(pkg, 'npm-slay', 'slay.cjs')));
    assert.equal(exec('slay', ['--version']), 'v0.1.0');
    checkScan(exec('slay', scan));
  }
  npm(['uninstall', '--global', '--offline', '--prefix', prefix, name]);
  assert(!fs.existsSync(pkg));
  for (const file of (win ? ['slay', 'slay.cmd', 'slay.ps1'] : ['slay'])) {
    assert.equal(fs.lstatSync(path.join(bin, file), { throwIfNoEntry: false }), undefined);
  }
  assert.equal(fs.readFileSync(path.join(prefix, 'unrelated.txt'), 'utf8'), 'not package-owned');
  assert.equal(fs.readFileSync(marker, 'utf8'), 'scan-only sentinel');
  console.log('PASS: exact packed source, real explicit npm exec, native version/read-only scan, npm-owned uninstall and sentinels; ' + process.platform + '/' + process.arch);
} finally {
  fs.rmSync(root, { recursive: true, force: true });
}

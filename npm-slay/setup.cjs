'use strict';
const { spawnSync } = require('node:child_process');
const { join } = require('node:path');
const win = process.platform === 'win32';
const candidates = win ? [['py', '-3'], ['python']] : [['python3']];
for (const [python, ...flags] of candidates) {
  const probe = spawnSync(python, [...flags, '-I', '-B', '-c', 'import sys; sys.exit(sys.version_info < (3, 12))'], {stdio: 'ignore'});
  if (probe.status !== 0) continue;
  const result = spawnSync(python, [...flags, '-I', '-B', join(__dirname, 'build.py'), process.argv[2]], {stdio: 'inherit', shell: false});
  if (result.error) console.error(result.error.message);
  process.exit(result.status ?? 1);
}
console.error('SLAY source preview requires Python 3.12+ on PATH, Git, curl and Clang 16+. No release binary was installed.');
process.exitCode = 1;

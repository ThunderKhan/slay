#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { spawnSync } = require('node:child_process');
const { constants } = require('node:os');
const revision = '57a1b92db217defad6b85bb2efaf85bf829ea79a';
const target = { 'linux-x64':'linux-x86_64', 'darwin-arm64':'macos-arm64', 'win32-x64':'windows-x86_64' }[process.platform + '-' + process.arch];
function main() {
  if (!target) throw Error('Unsupported platform for this native preview.');
  const dir = path.resolve(__dirname, '..', '.slay-native');
  const exe = path.join(dir, process.platform === 'win32' ? 'slay.exe' : 'slay');
  const manifest = path.join(dir, 'verified.json');
  if (!fs.existsSync(manifest)) throw Error('Native install is incomplete. Use a user-owned npm prefix, enable this trusted package\'s install script, and reinstall.');
  if (!fs.lstatSync(dir).isDirectory() || !fs.lstatSync(manifest).isFile() || fs.statSync(manifest).size > 1024 ||
      !fs.lstatSync(exe).isFile() || fs.statSync(exe).size > 134217728) throw Error('Unexpected native package contents.');
  const stamp = JSON.parse(fs.readFileSync(manifest, 'utf8'));
  if (stamp.target !== target || stamp.revision !== revision || !/^[0-9a-f]{64}$/.test(stamp.sha256) ||
      crypto.createHash('sha256').update(fs.readFileSync(exe)).digest('hex') !== stamp.sha256)
    throw Error('Native runtime verification failed. Reinstall the trusted package.');
  const args = process.argv.slice(2);
  if (process.platform !== 'win32' && typeof process.execve === 'function')
    return process.execve(exe, [exe, ...args], process.env);
  const child = spawnSync(exe, args, {stdio:'inherit', shell:false, windowsHide:false});
  if (child.error) throw child.error;
  return child.status ?? (child.signal ? 128 + (constants.signals[child.signal] || 0) : 1);
}
try { process.exitCode = main(); } catch (err) { console.error('SLAY: ' + err.message); process.exitCode = 1; }

// Offline npm transport tests. No claim about native compilation is made here.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const {spawnSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const t = require('node:test');
const repo = path.resolve(__dirname, '../..');
t.test('packed contents, ignore-scripts refusal, wrapper identity and npm-owned uninstall', () => {
 const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'slay npm proof '));
 try {
  const prefix=path.join(temp,'prefix'), foreign=path.join(temp,'unrelated'), cache=path.join(temp,'cache');
  fs.mkdirSync(prefix); fs.mkdirSync(foreign); fs.writeFileSync(path.join(foreign,'keep'),'not slay');
  const env={...process.env,npm_config_cache:cache,npm_config_audit:'false',npm_config_fund:'false',npm_config_update_notifier:'false',npm_config_userconfig:path.join(temp,'npmrc')};
  function run(exe,args,cwd=foreign){return spawnSync(exe,args,{cwd,env,encoding:'utf8',shell:false});}
  function npm(args,cwd){const win=process.platform==='win32'; const cli=win?path.join(path.dirname(process.execPath),'node_modules','npm','bin','npm-cli.js'):null; return run(win?process.execPath:'npm',win?[cli,...args]:args,cwd);}
  function ok(r){assert.equal(r.status,0,JSON.stringify({error:r.error,stdout:r.stdout,stderr:r.stderr}));}
  let r=npm(['pack','--json','--ignore-scripts','--pack-destination',temp],repo); ok(r);
  const pack=JSON.parse(r.stdout)[0]; assert(!JSON.parse(fs.readFileSync(path.join(repo,'package.json'))).scripts); assert(pack.files.some(f=>f.path==='npm-slay/build.py'));
  assert(!pack.files.some(f=>f.path.startsWith('website/')||f.path.startsWith('.slay-native/')));
  // A synthetic generated native package exercises transport without a network compiler.
  const fixture=path.join(temp,'native fixture'); fs.mkdirSync(path.join(fixture,'npm-slay'),{recursive:true});
  // Reproduce a Git checkout with CRLF (native npm normalizes the bin's shebang).
  const {canonicalLauncher}=require('../../npm-slay/install.cjs');
  const checkoutLauncher=fs.readFileSync(path.join(repo,'npm-slay','slay.cjs'),'utf8').replace(/\r?\n/g,'\r\n');
  const stagedLauncher=canonicalLauncher(checkoutLauncher);
  assert(stagedLauncher.startsWith('#!/usr/bin/env node\n'));
  assert.equal(stagedLauncher.slice(stagedLauncher.indexOf('\n')+1),checkoutLauncher.slice(checkoutLauncher.indexOf('\n')+1));
  assert.equal(canonicalLauncher(stagedLauncher),stagedLauncher);
  fs.writeFileSync(path.join(fixture,'npm-slay','slay.cjs'),stagedLauncher);
  fs.writeFileSync(path.join(fixture,'package.json'),JSON.stringify({name:'@thunderkhan/slay',version:'0.1.0-preview.1',private:true,bin:{slay:'npm-slay/slay.cjs'}}));
  r=npm(['pack','--json','--ignore-scripts','--pack-destination',temp],fixture);ok(r);
  r=npm(['install','--global','--offline','--ignore-scripts','--prefix',prefix,path.join(temp,JSON.parse(r.stdout)[0].filename)]);ok(r);
  const win=process.platform==='win32', pkg=path.join(prefix,...(win?[]:['lib']),'node_modules','@thunderkhan','slay');
  const launcher=path.join(pkg,'npm-slay','slay.cjs'),bin=path.join(prefix,...(win?[]:['bin']),win?'slay.cmd':'slay');
  assert(fs.existsSync(bin)); assert.equal(fs.readFileSync(launcher,'utf8'),stagedLauncher); const invoke=args=>win?run(process.execPath,[launcher,...args]):run(bin,args);
  r=invoke(['--version']);assert.notEqual(r.status,0);assert.match(r.stderr,/Native install is incomplete/);
  const native=path.join(pkg,'.slay-native');fs.mkdirSync(native);
  const exe=path.join(native,win?'slay.exe':'slay');fs.copyFileSync(process.execPath,exe); if(!win)fs.chmodSync(exe,0o755);
  const probe=path.join(foreign,'probe.cjs');fs.writeFileSync(probe,"console.log(JSON.stringify([process.cwd(),...process.argv.slice(2)]));process.exit(17)");
  const target={'linux-x64':'linux-x86_64','darwin-arm64':'macos-arm64','win32-x64':'windows-x86_64'}[process.platform+'-'+process.arch];
  const stamp={target,revision:'57a1b92db217defad6b85bb2efaf85bf829ea79a',sha256:'0'.repeat(64)};
  const stampPath=path.join(native,'verified.json');fs.writeFileSync(stampPath,JSON.stringify(stamp));
  r=invoke([probe]);assert.notEqual(r.status,0);assert.match(r.stderr,/verification failed/);
  stamp.sha256=createHash('sha256').update(fs.readFileSync(exe)).digest('hex');fs.writeFileSync(stampPath,JSON.stringify(stamp));
  r=invoke([probe,'hello world',';literal','--']);assert.equal(r.status,17,r.stderr);const [receivedCwd,...receivedArgs]=JSON.parse(r.stdout);assert.equal(fs.realpathSync.native(receivedCwd),fs.realpathSync.native(foreign));assert.deepEqual(receivedArgs,['hello world',';literal','--']);
  ok(npm(['uninstall','--global','--offline','--prefix',prefix,'@thunderkhan/slay']));
  assert(!fs.existsSync(pkg));assert(!fs.existsSync(bin));assert.equal(fs.readFileSync(path.join(foreign,'keep'),'utf8'),'not slay');
 } finally {fs.rmSync(temp,{recursive:true,force:true});}
});

t.test('a successful npm exit is not sufficient: missing or redirected permanent package is refused', () => {
 const {verifyPermanent}=require('../../npm-slay/install.cjs');
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'slay postcondition '));
 try{
   const prefix=path.join(root,'prefix'),stage=path.join(root,'staging'),cwd=path.join(root,'empty');
   for(const dir of [prefix,stage,cwd])fs.mkdirSync(dir);
   assert.throws(()=>verifyPermanent(prefix,stage,[],cwd),/ENOENT|not installed/);
   const pkg=path.join(prefix,...(process.platform==='win32'?[]:['lib']),'node_modules','@thunderkhan','slay');
   fs.mkdirSync(pkg,{recursive:true});fs.writeFileSync(path.join(stage,'package.json'),'{}');fs.writeFileSync(path.join(pkg,'package.json'),'{"different":true}');
   assert.throws(()=>verifyPermanent(prefix,stage,[],cwd),/differs from/);
   fs.copyFileSync(path.join(stage,'package.json'),path.join(pkg,'package.json'));
   assert.throws(()=>verifyPermanent(prefix,stage,[],cwd),/ENOENT|shim/);
 }finally{fs.rmSync(root,{recursive:true,force:true});}
});

t.test('recognizes npm-generated Windows shim target with a single path separator', () => {
 const {isExpectedWindowsShim}=require('../../npm-slay/install.cjs');
 const parts=['node_modules','@thunderkhan','slay','npm-slay','slay.cjs'];
 assert(isExpectedWindowsShim('%dp0%'+String.fromCharCode(92)+parts.join(String.fromCharCode(92))));
 assert(isExpectedWindowsShim('$basedir/'+parts.join('/')));
 assert(!isExpectedWindowsShim('%~dp0/not-slay/other.cmd'));
});

t.test('Windows installer subprocess does not inherit PowerShell 7 module paths', () => {
 const script="import runpy,sys,os; f=runpy.run_path(sys.argv[1])['native_installer_env']; g=f.__globals__; os.environ['PSModulePath']='not-a-real-module-path'; sys.platform='win32'; child=f(); assert not any(k.casefold()=='psmodulepath' for k in child); assert dict((k.casefold(),v) for k,v in os.environ.items())['psmodulepath']=='not-a-real-module-path'; sys.platform='linux'; assert dict((k.casefold(),v) for k,v in f().items())['psmodulepath']=='not-a-real-module-path'";
 const win=process.platform==='win32';const python=win?'python':'python3';
 const result=spawnSync(python,['-I','-B','-c',script,path.join(repo,'npm-slay','build.py')],{encoding:'utf8',shell:false});
 assert.equal(result.status,0,JSON.stringify({error:result.error,stdout:result.stdout,stderr:result.stderr}));
});

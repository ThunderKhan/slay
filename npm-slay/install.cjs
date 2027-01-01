#!/usr/bin/env node
// Explicit source installer. No npm install/prepare/postinstall lifecycle scripts.
'use strict';
const fs=require('node:fs'), os=require('node:os'), p=require('node:path');
const {spawnSync}=require('node:child_process');
const {createHash}=require('node:crypto');
const win=process.platform==='win32', name='@thunderkhan/slay', version='0.1.0-preview.1';
const norm=s=>win?p.resolve(s).toLowerCase():p.resolve(s);
function inside(parent,child){ const rel=p.relative(norm(parent),norm(child)); return rel===''||(!rel.startsWith('..'+p.sep)&&rel!=='..'&&!p.isAbsolute(rel)); }
function lexists(file){try{fs.lstatSync(file);return true;}catch(e){if(e.code==='ENOENT')return false;throw e;}}
function cli(){const choices=[process.env.npm_execpath,p.join(p.dirname(process.execPath),'node_modules/npm/bin/npm-cli.js'),p.resolve(p.dirname(process.execPath),'../lib/node_modules/npm/bin/npm-cli.js')];for(const entry of choices){if(!entry||!fs.existsSync(entry))continue;const real=fs.realpathSync(entry);if(p.basename(real)==='npm-cli.js')return real;}throw Error('Run this installer through npx with npm available.');}
function run(args,cwd,quiet=false){const r=spawnSync(process.execPath,args,{cwd,encoding:'utf8',shell:false,stdio:quiet?['ignore','pipe','inherit']:'inherit'});if(r.error)throw r.error;if(r.status!==0)throw Error('Installer step failed ('+(r.signal||r.status)+').');return quiet?r.stdout.trim():null;}
function prefixCheck(prefix){
 if (!p.isAbsolute(prefix)||!inside(os.homedir(),prefix)||norm(prefix)===norm(os.homedir()))throw Error('Use a user-owned npm global prefix under your home directory, without sudo. No PATH changes made.');
 const bin=win?prefix:p.join(prefix,'bin'), packageDir=p.join(prefix,...(win?[]:['lib']),'node_modules',...name.split('/'));
 // Walk from HOME, not /tmp or /Users, and reject redirected or shared writers.
 // Windows ownership/ACLs are not inferred from POSIX mode bits.
 for(const end of [...new Set([bin,p.dirname(packageDir)])]){
    const home=os.homedir();let cur=home;
    for(const part of ['',...p.relative(home,end).split(p.sep)]){
       if(part)cur=p.join(cur,part);if(!lexists(cur))break;
       const st=fs.lstatSync(cur);
       if(!st.isDirectory()||(!win&&(st.uid!==process.getuid()||(st.mode&0o022)!==0)))
          throw Error('Use ordinary private user-owned npm prefix directories, not redirected or shared-writable paths: '+cur);
       if(!inside(fs.realpathSync(home),fs.realpathSync(cur)))throw Error('npm prefix resolves outside the user home.');
    }
 }
 if(lexists(packageDir))throw Error('An existing SLAY package is present. Inspect it and uninstall before reinstalling; nothing overwritten.');
 const names=win?[...new Set(['slay','slay.exe','slay.cmd','slay.ps1','slay.bat','slay.com',...(process.env.PATHEXT||'').split(';').filter(ext=>/^\.[a-z0-9]+$/i.test(ext)).map(ext=>'slay'+ext.toLowerCase())])]:['slay'];
 if(names.some(n=>lexists(p.join(bin,n))))throw Error('An existing slay command is present in the npm prefix. Nothing overwritten.');
 const dirs=(process.env.PATH||'').split(p.delimiter).filter(Boolean);
 if(!dirs.some(d=>norm(d)===norm(bin)))throw Error('Add your user npm bin directory to PATH first: '+bin+'. This installer never changes PATH.');
 for(const dir of dirs)for(const n of names){
    const file=p.join(dir,n);if(lexists(file))throw Error('Another slay command is on PATH: '+file+'. Nothing overwritten.');
 }
 return bin;
}
// Match npm bin-links' deterministic hashbang normalization before packing,
// so the verified bytes are already the bytes that npm installs.
function canonicalLauncher(source){return source.replace(/^(#![^\n]+)\r\n/,'$1\n');}
function isExpectedWindowsShim(text){return text.split(String.fromCharCode(92)).join('/').toLowerCase().includes('node_modules/@thunderkhan/slay/npm-slay/slay.cjs');}
function verifyPermanent(prefix,stage,files,cwd){
 const bin=win?prefix:p.join(prefix,'bin'),pkg=p.join(prefix,...(win?[]:['lib']),'node_modules',...name.split('/'));
 const digest=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
 if(!fs.lstatSync(pkg).isDirectory())throw Error('Native package not installed in the expected prefix.');
 for(const file of [...files,'package.json']){
    const permanent=p.join(pkg,file);
    if(!fs.lstatSync(permanent).isFile()||!inside(fs.realpathSync(pkg),fs.realpathSync(permanent))||digest(p.join(stage,file))!==digest(permanent))throw Error('Installed package differs from the verified local pack: '+file);
 }
 const launcher=p.join(pkg,'npm-slay','slay.cjs');
 if(win){
    for(const n of ['slay.cmd','slay.ps1']){
       const f=p.join(bin,n);if(!fs.lstatSync(f).isFile()||!isExpectedWindowsShim(fs.readFileSync(f,'utf8')))throw Error('Missing or unexpected permanent npm shim: '+n);
    }
 }else if(!fs.lstatSync(p.join(bin,'slay')).isSymbolicLink()||fs.realpathSync(p.join(bin,'slay'))!==fs.realpathSync(launcher))throw Error('Global slay command does not point to the verified launcher.');
 const first=(process.env.PATH||'').split(p.delimiter).filter(Boolean).map(d=>p.join(d,win?'slay.cmd':'slay')).find(lexists);
 if(!first||norm(first)!==norm(p.join(bin,win?'slay.cmd':'slay')))throw Error('Bare slay does not resolve to the installed npm shim.');
 // Fixed command text only. No user-supplied filename or argument is interpolated.
 const exe=win?p.join(process.env.SystemRoot||'C:\\Windows','System32','cmd.exe'):'slay';
 const args=win?['/d','/s','/c','slay.cmd --version']:['--version'];
 const r=spawnSync(exe,args,{cwd,shell:false,encoding:'utf8',timeout:30000});if(r.error||r.status!==0||r.stdout.trim()!=='v0.1.0')throw Error('Installed command failed v0.1.0 verification. Inspect the npm prefix before retrying.');
}
function main(){
 const args=process.argv.slice(2);
 if(args.length!==1||args[0]!=='install'){console.error('Usage: npx github:ThunderKhan/slay install (source preview; see npm-slay/README.md).');return 2;}
 if(process.getuid?.()===0||process.env.SUDO_USER)throw Error('Do not run this source installer with sudo or as root.');
 const target={'linux-x64':'linux-x86_64','darwin-arm64':'macos-arm64','win32-x64':'windows-x86_64'}[process.platform+'-'+process.arch];if(!target)throw Error('Unsupported native host.');
 // npx prepends cache and project .bin directories. Never resolve Git, Python,
 // curl, Clang or the user's permanent command through those transient paths.
 process.env.PATH=(process.env.PATH||'').split(p.delimiter).filter(d=>d&&!(p.basename(d)==='.bin'&&p.basename(p.dirname(d))==='node_modules')).join(p.delimiter);
 const npm=cli(),prefix=run([npm,'prefix','--global'],undefined,true);
 prefixCheck(prefix);
 const tmp=fs.mkdtempSync(p.join(os.tmpdir(),'slay-npm-stage-'));
 try{
    const stage=p.join(tmp,'package');fs.mkdirSync(stage,{mode:0o700});
    run([p.join(__dirname,'setup.cjs'),stage],stage);
    fs.mkdirSync(p.join(stage,'npm-slay'));
    fs.writeFileSync(p.join(stage,'npm-slay','slay.cjs'),canonicalLauncher(fs.readFileSync(p.join(__dirname,'slay.cjs'),'utf8')));
    fs.chmodSync(p.join(stage,'npm-slay','slay.cjs'),0o755);
    const files=['npm-slay/slay.cjs',...['slay'+(win?'.exe':''),'LICENSE','NOTICE.md','USAGE.md','BLOOD-LICENSE','BLOOD-THIRD-PARTY-NOTICES.md','BLOOD-UNICODE-LICENSE.txt','verified.json'].map(n=>'.slay-native/'+n)];
    fs.writeFileSync(p.join(stage,'package.json'),JSON.stringify({name,version,private:true,license:'MIT',bin:{slay:'npm-slay/slay.cjs'},files,engines:{node:'>=22.15'}}));
    const packed=JSON.parse(run([npm,'pack','--json','--ignore-scripts','--offline','--pack-destination',tmp],stage,true));
    const entry=packed[0];if(!entry||entry.filename!=='thunderkhan-slay-'+version+'.tgz'||JSON.stringify(entry.files.map(x=>x.path).sort())!==JSON.stringify([...files,'package.json'].sort()))throw Error('Unexpected native package contents.');
    prefixCheck(prefix);
    run([npm,'install','--global','--prefix',prefix,'--ignore-scripts','--offline','--no-audit','--no-fund','--force=false','--bin-links=true','--dry-run=false',p.join(tmp,entry.filename)],stage);
    const clean=p.join(tmp,'verify-command');fs.mkdirSync(clean,{mode:0o700});
    verifyPermanent(prefix,stage,files,clean);
    console.log('Installed the native SLAY source preview. Run slay. To remove it: npm uninstall -g @thunderkhan/slay');
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
 return 0;
}
module.exports={prefixCheck,verifyPermanent,isExpectedWindowsShim,canonicalLauncher};
if(require.main===module){try{process.exitCode=main();}catch(e){console.error('SLAY: '+e.message);process.exitCode=1;}}

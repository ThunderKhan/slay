#!/usr/bin/env node
// Explicit source installer. No npm install/prepare/postinstall lifecycle scripts.
'use strict';
const fs=require('node:fs'), os=require('node:os'), p=require('node:path');
const {spawnSync}=require('node:child_process');
const win=process.platform==='win32', name='@thunderkhan/slay', version='0.1.0-preview.1';
const norm=s=>win?p.resolve(s).toLowerCase():p.resolve(s);
function inside(parent,child){ const rel=p.relative(norm(parent),norm(child)); return rel===''||(!rel.startsWith('..'+p.sep)&&rel!=='..'&&!p.isAbsolute(rel)); }
function lexists(file){try{fs.lstatSync(file);return true;}catch(e){if(e.code==='ENOENT')return false;throw e;}}
function cli(){const choices=[process.env.npm_execpath,p.join(p.dirname(process.execPath),'node_modules/npm/bin/npm-cli.js'),p.resolve(p.dirname(process.execPath),'../lib/node_modules/npm/bin/npm-cli.js')];for(const entry of choices){if(!entry||!fs.existsSync(entry))continue;const real=fs.realpathSync(entry);if(p.basename(real)==='npm-cli.js')return real;}throw Error('Run this installer through npx with npm available.');}
function run(args,cwd,quiet=false){const r=spawnSync(process.execPath,args,{cwd,encoding:'utf8',shell:false,stdio:quiet?['ignore','pipe','inherit']:'inherit'});if(r.error)throw r.error;if(r.status!==0)throw Error('Installer step failed ('+(r.signal||r.status)+').');return quiet?r.stdout.trim():null;}
function prefixCheck(prefix){
 if (!p.isAbsolute(prefix)||!inside(os.homedir(),prefix)||norm(prefix)===norm(os.homedir()))throw Error('Use a user-owned npm global prefix under your home directory, without sudo. No PATH changes made.');
 let anchor=prefix;while(!lexists(anchor)){const parent=p.dirname(anchor);if(parent===anchor)throw Error('No ordinary prefix ancestor');anchor=parent;}
 if(!inside(fs.realpathSync(os.homedir()),fs.realpathSync(anchor)))throw Error('npm prefix resolves outside the user home.');
 const bin=win?prefix:p.join(prefix,'bin'), packageDir=p.join(prefix,...(win?[]:['lib']),'node_modules',...name.split('/'));
 for(const dir of [bin,p.dirname(packageDir),p.dirname(p.dirname(packageDir))]){
    let ancestor=dir;while(!lexists(ancestor))ancestor=p.dirname(ancestor);
    if(!inside(fs.realpathSync(os.homedir()),fs.realpathSync(ancestor)))throw Error('Package or command directory resolves outside the user home.');
 }
 if(lexists(packageDir))throw Error('An existing SLAY package is present. Inspect it and uninstall before reinstalling; nothing overwritten.');
 const names=win?['slay','slay.exe','slay.cmd','slay.ps1','slay.bat','slay.com']:['slay'];
 if(names.some(n=>lexists(p.join(bin,n))))throw Error('An existing slay command is present in the npm prefix. Nothing overwritten.');
 const dirs=(process.env.PATH||'').split(p.delimiter).filter(Boolean);
 if(!dirs.some(d=>norm(d)===norm(bin)))throw Error('Add your user npm bin directory to PATH first: '+bin+'. This installer never changes PATH.');
 for(const dir of dirs)for(const n of names){
    const file=p.join(dir,n);if(lexists(file))throw Error('Another slay command is on PATH: '+file+'. Nothing overwritten.');
 }
 return bin;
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
    fs.copyFileSync(p.join(__dirname,'slay.cjs'),p.join(stage,'npm-slay','slay.cjs'));
    fs.chmodSync(p.join(stage,'npm-slay','slay.cjs'),0o755);
    const files=['npm-slay/slay.cjs',...['slay'+(win?'.exe':''),'LICENSE','NOTICE.md','USAGE.md','BLOOD-LICENSE','BLOOD-THIRD-PARTY-NOTICES.md','BLOOD-UNICODE-LICENSE.txt','verified.json'].map(n=>'.slay-native/'+n)];
    fs.writeFileSync(p.join(stage,'package.json'),JSON.stringify({name,version,private:true,license:'MIT',bin:{slay:'npm-slay/slay.cjs'},files,engines:{node:'>=22.15'}}));
    const packed=JSON.parse(run([npm,'pack','--json','--ignore-scripts','--offline','--pack-destination',tmp],stage,true));
    const entry=packed[0];if(!entry||entry.filename!=='thunderkhan-slay-'+version+'.tgz'||JSON.stringify(entry.files.map(x=>x.path).sort())!==JSON.stringify([...files,'package.json'].sort()))throw Error('Unexpected native package contents.');
    prefixCheck(prefix);
    run([npm,'install','--global','--prefix',prefix,'--ignore-scripts','--offline','--no-audit','--no-fund','--force=false',p.join(tmp,entry.filename)],stage);
    console.log('Installed the native SLAY source preview. Run slay. To remove it: npm uninstall -g @thunderkhan/slay');
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
 return 0;
}
try{process.exitCode=main();}catch(e){console.error('SLAY: '+e.message);process.exitCode=1;}

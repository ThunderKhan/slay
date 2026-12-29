import assert from 'node:assert/strict'
import {mkdtempSync,mkdirSync,writeFileSync,rmSync,readFileSync,symlinkSync,existsSync,lstatSync,readdirSync,linkSync} from 'node:fs'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {firstValueFrom,lastValueFrom,toArray} from 'rxjs'
import {Npkill,type NpkillInterface} from './index.js'

const root=mkdtempSync(join(tmpdir(),'slay-consumer-'))
try {
  const api:NpkillInterface=new Npkill()
  const path=join(root,'node_modules')
  mkdirSync(path)
  writeFileSync(join(path,'data'),'abc')
  const rows=await lastValueFrom(api.startScan$(root,{targets:['node_modules']}).pipe(toArray()))
  assert.equal(rows[0].path,path)
  assert.deepEqual(Object.keys(rows[0]).sort(),["path","riskAnalysis"])
  const data = lstatSync(join(path,'data'))
  const allocated = typeof data.blocks === 'number' ? data.blocks * 512 : data.size
  assert.equal((await firstValueFrom(api.getSize$(path))).size,allocated)
  assert.equal((await firstValueFrom(api.getNewestFile$(path)))?.name,'data')
  await assert.rejects(firstValueFrom(api.delete$('.')))
  assert.equal((await firstValueFrom(api.delete$(path,{dryRun:true}))).success,true)
  assert(api.validateRoot(path).isValid)
  const sub=api.startScan$(root,{targets:['node_modules']}).subscribe()
  api.stopScan()
  assert(sub.closed)
  assert.equal((await firstValueFrom(api.delete$(path))).success,true)
  assert(!api.validateRoot(path).isValid)
  // Real adapter operations in this disposable root; no service double.
  const leaf = join(root,'entry')
  writeFileSync(leaf,'keep')
  assert.equal((await firstValueFrom(api.delete$(leaf,{dryRun:true}))).success,true)
  assert.equal(readFileSync(leaf,'utf8'),'keep')
  assert.equal((await firstValueFrom(api.delete$(join(leaf,'not-a-directory')))).success,false)
  const alias = join(root,'hardlink-alias')
  linkSync(leaf,alias)
  const link = join(root,'file-link')
  symlinkSync(leaf,link)
  assert.equal((await firstValueFrom(api.delete$(link))).success,true)
  assert.equal(readFileSync(leaf,'utf8'),'keep')
  assert(!existsSync(link))
  const dangling = join(root,'dangling')
  symlinkSync(join(root,'no-referent'),dangling)
  assert.equal((await firstValueFrom(api.delete$(dangling))).success,true)
  assert.throws(()=>lstatSync(dangling),{code:'ENOENT'})
  const linkedDir = join(root,'linked-dir')
  symlinkSync(root,linkedDir,'dir')
  assert.equal((await firstValueFrom(api.delete$(join(linkedDir,'entry')))).success,false)
  assert.equal(readFileSync(leaf,'utf8'),'keep')
  assert.equal((await firstValueFrom(api.delete$(linkedDir+'/'))).success,true)
  assert.equal(readFileSync(leaf,'utf8'),'keep')
  assert.equal((await firstValueFrom(api.delete$(leaf))).success,true)
  assert(!existsSync(leaf))
  assert.equal(readFileSync(alias,'utf8'),'keep')
  assert.equal((await firstValueFrom(api.delete$(leaf))).success,true)
  assert.equal((await firstValueFrom(api.delete$(join(root,'missing','nested')))).success,true)
  assert(!readdirSync(root).some(n=>n.startsWith('.slay-')))
} finally {rmSync(root,{recursive:true,force:true})}

import {of, Subject} from 'rxjs'
const events=new Subject<string>()
let stops=0
const injected=new Npkill({fileService:{
  isValidRootFolder:()=>({isValid:true}),
  listDir:()=>events,
  isDangerous:()=>({isSensitive:false}),
  getSize:()=>of(42),
  getRecentModificationInDir:async()=>null,
  delete:async()=>false,
  stopScan:()=>{stops++}
}})
const sub=injected.startScan$(root,{targets:['app']}).subscribe()
assert(events.observed)
sub.unsubscribe()
assert(!events.observed)
injected.stopScan()
assert.equal(stops,1)
assert.equal((await firstValueFrom(injected.getSize$(root))).size,42)
assert.equal((await firstValueFrom(injected.delete$(root))).success,false)
await assert.rejects(firstValueFrom(injected.startScan$(root,{targets:['app'],performRiskAnalysis:'no' as unknown as boolean})))
const log=firstValueFrom(injected.getLogs$())
await firstValueFrom(injected.getSize$(root))
assert.match((await log).message,/Size/)

import assert from 'node:assert/strict'
import {mkdtempSync,mkdirSync,writeFileSync,rmSync} from 'node:fs'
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
  assert.equal((await firstValueFrom(api.getSize$(path))).size,3)
  assert.equal((await firstValueFrom(api.getNewestFile$(path)))?.name,'data')
  await assert.rejects(firstValueFrom(api.delete$('.')))
  assert.equal((await firstValueFrom(api.delete$(path,{dryRun:true}))).success,true)
  assert(api.validateRoot(path).isValid)
  const sub=api.startScan$(root,{targets:['node_modules']}).subscribe()
  api.stopScan()
  assert(sub.closed)
  assert.equal((await firstValueFrom(api.delete$(path))).success,true)
  assert(!api.validateRoot(path).isValid)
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

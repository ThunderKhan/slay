import assert from 'node:assert/strict'
import {accessSync,chmodSync,constants as fsConstants,mkdtempSync,mkdirSync,readFileSync,rmSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {type Observable,firstValueFrom,lastValueFrom,of,ReplaySubject,Subject,toArray} from 'rxjs'
import {Npkill,type LogEntry,type ScanOptions,type TargetDefinition,type ScanResult} from './index.js'

const root=mkdtempSync(join(tmpdir(),'slay-contract-'))
const targets={targets:['node_modules']}
const a=join(root,'a','node_modules')
const b=join(root,'b','node_modules')
function logs(api:Npkill) {
  const entries:LogEntry[]=[]
  const state={completed:false}
  const sub=api.getLogs$().subscribe({next:e=>entries.push(e),complete:()=>state.completed=true})
  return {entries,state,sub}
}
try {
  mkdirSync(a,{recursive:true})
  mkdirSync(b,{recursive:true})
  const native=new Npkill()

  // Public validators agree with the scan error channel.
  assert.deepEqual(native.validateRoot(root),{isValid:true})
  const invalid=join(root,'missing')
  const reason=native.validateRoot(invalid).invalidReason!
  await assert.rejects(firstValueFrom(native.startScan$(invalid,targets)),error=>
    error instanceof Error && error.message.includes(reason))
  const regular=join(root,'file')
  writeFileSync(regular,'safe')
  assert(!native.validateRoot(regular).isValid)
  if(process.platform!=='win32' && process.getuid?.()!==0) {
    for(const permissions of [0o311,0o644]) {
      chmodSync(a,permissions)
      try {
        assert.throws(()=>accessSync(a,fsConstants.R_OK|fsConstants.X_OK))
        assert(!native.validateRoot(a).isValid)
      } finally { chmodSync(a,0o700) }
    }
  }

  for(const target of ['*.log','pkg/dist','pkg\\dist','{a,b}','[ab]','cache?',
    {target:'target*',nextTo:['Cargo.toml']},{target:'target',nextTo:['*.toml']},
    {target:'.venv',contains:['*.cfg']}] satisfies TargetDefinition[]) {
    await assert.rejects(firstValueFrom(native.startScan$(root,{targets:[target]})),/reserved/)
  }
  for(const key of ['targets','exclude','useDefaultIgnore','performRiskAnalysis']) {
    const options={...targets,[key]:null} as unknown as ScanOptions
    await assert.rejects(firstValueFrom(native.startScan$(root,options)),error=>
      error instanceof Error && error.message.includes(key))
  }
  const proxy= new Proxy(['node_modules'],{})
  await assert.rejects(firstValueFrom(native.startScan$(root,{targets:proxy})),{name:'DataCloneError'})
  const mutable: {targets:string[];performRiskAnalysis:boolean;filter:()=>boolean} = {targets:['node_modules'],performRiskAnalysis:true,filter:()=>true}
  const firstRows:ScanResult[]=[]
  await new Promise<void>((resolve,reject)=>{
    native.startScan$(root,mutable).subscribe({
      next:row=>{firstRows.push(row);mutable.targets=['other'];mutable.performRiskAnalysis=false},
      error:reject,complete:resolve
    })
  })
  assert.deepEqual(firstRows.map(r=>r.path).sort(),[a,b].sort())
  assert(firstRows.every(r=>r.riskAnalysis!==undefined))
  assert.deepEqual(await lastValueFrom(native.startScan$(root,mutable).pipe(toArray())),[])
  assert.deepEqual((await lastValueFrom(native.startScan$(root,targets).pipe(toArray()))).map(r=>r.path).sort(),[a,b].sort())

  // Real child-process lifecycle, not just the controllable service below.
  const simultaneous=await Promise.allSettled([
    lastValueFrom(native.startScan$(root,targets).pipe(toArray())),
    lastValueFrom(native.startScan$(root,targets).pipe(toArray())),
  ])
  assert.equal(simultaneous[0].status,'fulfilled')
  assert.equal(simultaneous[1].status,'rejected')
  if(simultaneous[0].status==='fulfilled')
    assert.deepEqual(simultaneous[0].value.map(r=>r.path).sort(),[a,b].sort())
  const stoppedRows:ScanResult[]=[]
  await new Promise<void>((resolve,reject)=>{
    native.startScan$(root,targets).subscribe({
      next:row=>{stoppedRows.push(row);native.stopScan()},complete:resolve,error:reject
    })
  })
  assert.equal(stoppedRows.length,1)
  const parallel=await Promise.all([native,new Npkill()].map(api=>lastValueFrom(api.startScan$(root,targets).pipe(toArray()))))
  for(const rows of parallel) assert.deepEqual(rows.map(r=>r.path).sort(),[a,b].sort())

  // A relative file name is allowed, but dot components are not normalized
  // into a different deletion request. No real remover is used in these cases.
  const previousCwd=process.cwd()
  process.chdir(root)
  try {
    let customDeletes=0
    const readOnly=new Npkill({fileService:{
      isValidRootFolder:()=>({isValid:true}),listDir:()=>of(),isDangerous:()=>({isSensitive:false}),
      stopScan:()=>{},getSize:()=>of(0),getRecentModificationInDir:async()=>null,
      delete:async()=>{customDeletes++;return false}
    }})
    const denied=['./file','a/./file','a/../file','file/.','file/..']
    if(process.platform==='win32') denied.push('a\\..\\file','a\\./file','a/..\\file')
    for(const path of denied) {
      await assert.rejects(firstValueFrom(native.delete$(path,{dryRun:true})),/dot path components/)
      await assert.rejects(firstValueFrom(readOnly.delete$(path)),/dot path components/)
    }
    for(const path of ['', '   ', '\t', '\u00a0', '\0', ' \0']) {
      await assert.rejects(firstValueFrom(native.delete$(path,{dryRun:true})),/Invalid path/)
      await assert.rejects(firstValueFrom(readOnly.delete$(path)),/Invalid path/)
    }
    for(const path of ['file','a/node_modules','name..suffix',...(process.platform==='win32'?[]:['a\\..\\file'])]) {
      assert.deepEqual(await firstValueFrom(native.delete$(path,{dryRun:true})),{path:join(root,path),success:true})
    }
    assert.equal(customDeletes,0)
    assert.equal(readFileSync(regular,'utf8'),'safe')
  } finally {process.chdir(previousCwd)}

  const replay=logs(native)
  assert.match(replay.entries[0].message,/started/)
  assert(replay.entries.some(e=>e.message.includes('Target found:')))
  assert(replay.entries.some(e=>e.message.includes('Search completed')))
  assert(!replay.state.completed)
  const other=logs(new Npkill())
  const previous=other.entries.length
  const before=replay.entries.length
  await firstValueFrom(native.delete$(regular,{dryRun:true}))
  assert(replay.entries.slice(before).some(e=>e.message.includes(regular)&&e.message.includes('dry run')))
  assert.equal(other.entries.length,previous)
  const again=logs(native)
  assert.deepEqual(again.entries,replay.entries)
  again.sub.unsubscribe()
  replay.sub.unsubscribe()
  other.sub.unsubscribe()

  // A deliberately controllable file service tests cold subscriptions and
  // scan ownership without timing assumptions or performing any mutations.
  const scan=new Subject<string>()
  const size=new Subject<number>()
  let starts=0, stops=0, deletes=0
  let failStart=false
  const api=new Npkill({fileService:{
    isValidRootFolder:()=>({isValid:true}),
    listDir:()=>{starts++;if(failStart) throw Error('fixture scan failed');return scan},
    isDangerous:()=>({isSensitive:false}),
    getSize:()=>size,
    getRecentModificationInDir:async()=>null,
    stopScan:()=>{stops++},
    delete:()=>{
      deletes++
      return Promise.resolve(true)
    }
  }})
  const cold=api.startScan$(root,targets)
  assert.equal(starts,0)
  const received:ScanResult[]=[]
  let completed=false
  const first=cold.subscribe({next:r=>received.push(r),complete:()=>{completed=true}})
  assert.equal(starts,1)
  await assert.rejects(firstValueFrom(api.startScan$(root,targets)),/already running/)
  assert.equal(starts,1)
  scan.next(a)
  assert.deepEqual(received.map(r=>r.path),[a])
  const measurement=firstValueFrom(api.getSize$(root))
  api.stopScan()
  assert(completed && first.closed)
  assert.equal(stops,1)
  assert(!scan.observed)
  assert(size.observed)
  scan.next(b)
  assert.deepEqual(received.map(r=>r.path),[a])
  size.next(43)
  assert.deepEqual(await measurement,{size:43})

  const resubscribed=cold.subscribe()
  assert.equal(starts,2)
  resubscribed.unsubscribe()
  assert(!scan.observed)
  failStart=true
  await assert.rejects(firstValueFrom(cold),/fixture scan failed/)
  failStart=false
  const next=cold.subscribe()
  assert(scan.observed)
  next.unsubscribe()

  // The completed scan's finalizer must never release its replacement.
  let replacement: ReturnType<typeof cold.subscribe>|undefined
  const closing=cold.subscribe({complete:()=>{replacement=cold.subscribe()}})
  api.stopScan()
  assert(closing.closed && replacement && !replacement.closed)
  await assert.rejects(firstValueFrom(cold),/already running/)
  replacement?.unsubscribe()
  assert(!scan.observed)

  const dry=await firstValueFrom(api.delete$(regular,{dryRun:true}))
  assert(dry.success)
  assert.equal(deletes,0)
  const deletionErrors=logs(api)
  const refused=await firstValueFrom(api.delete$(regular,{dryRun:undefined}))
  assert(!refused.success && refused.error.code==='ENOTSUP')
  assert.equal(deletes,0)
  assert(deletionErrors.entries.some(e=>e.level==='error'&&e.message.includes('Live removal is unavailable')))
  deletionErrors.sub.unsubscribe()

  // Exercise the actual process I/O path without staging or deleting a file.
  // A local fixture executable deliberately writes stderr *after* stdout.
  if(process.platform!=='win32') {
    const executable=join(root,'diagnostic-fixture')
    writeFileSync(executable,`#!/usr/bin/env node
const path=require('node:path')
const target=process.argv[4]
const mode=path.basename(target)
if(mode==='recovery') {
  process.stdout.write('false\\n')
  setTimeout(()=>process.stderr.write('Removal interrupted. Inspect '+JSON.stringify(path.join(path.dirname(target),'.slay-fixture'))+' for pending before retrying.\\n'),10)
} else if(mode==='failed') {
  process.stdout.write('true\\n')
  process.stderr.write('Native operation failed.\\n')
  process.exitCode=2
} else {
  process.stdout.write((mode==='success'?'true':mode==='invalid'?'"true"':'false')+'\\n')
}
`,{mode:0o700})
    const diagnosticApi=new Npkill({binary:executable})
    const recovery=join(root,'recovery')
    const recoveryText='Removal interrupted. Inspect '+JSON.stringify(join(root,'.slay-fixture'))+' for pending before retrying.'
    assert.deepEqual(await firstValueFrom(diagnosticApi.delete$(recovery)),
      {path:recovery,success:false,error:{message:recoveryText}})
    for(const [mode,message] of [['failed','Native operation failed.'],['invalid','Invalid native removal response'],['refused','Removal refused']]) {
      const path=join(root,mode)
      assert.deepEqual(await firstValueFrom(diagnosticApi.delete$(path)),{path,success:false,error:{message}})
    }
    const success=join(root,'success')
    assert.deepEqual(await firstValueFrom(diagnosticApi.delete$(success)),{path:success,success:true})
    const noBinary=new Npkill({binary:join(root,'no-executable')})
    const failure=await firstValueFrom(noBinary.delete$(regular))
    assert(!failure.success && failure.error.code==='ENOENT')
  }

  // Native reads return exactly one value, and only after a successful exit.
  // A late diagnostic or an extra JSON frame must never be hidden by take(1).
  if(process.platform!=='win32') {
    const reader=join(root,'read-fixture')
    writeFileSync(reader,`#!/usr/bin/env node
const [, , , operation, target]=process.argv
const mode=require('node:path').basename(target)
const good=operation==='size' ? 0 : {path:target,modificationTime:0}
if(mode==='failure'){
  process.stdout.write(JSON.stringify(good)+'\\n')
  setTimeout(()=>{process.stderr.write('measurement incomplete');process.exitCode=2},10)
} else if(mode==='duplicate') process.stdout.write(JSON.stringify(good)+'\\n'+JSON.stringify(good)+'\\n')
else if(mode==='wrong') process.stdout.write(operation==='size' ? '"zero"' : '{"path":false,"modificationTime":null}')
else if(mode==='valid') process.stdout.write(JSON.stringify(good))
`,{mode:0o700})
    const api=new Npkill({binary:reader})
    for(const operation of ['getSize$','getNewestFile$'] as const) {
      for(const mode of ['failure','duplicate','wrong','empty']) {
        const events=await new Promise<{values:unknown[];error?:Error}>(resolve=>{
          const values:unknown[]=[]
          const stream:Observable<unknown>=api[operation](join(root,mode))
          stream.subscribe({
            next:value=>values.push(value),error:error=>resolve({values,error}),complete:()=>resolve({values})
          })
        })
        assert.deepEqual(events.values,[],operation+': '+mode)
        assert(events.error instanceof Error,operation+': '+mode)
        if(mode==='failure') assert.match(events.error.message,/measurement incomplete/)
      }
    }
    assert.deepEqual(await firstValueFrom(api.getSize$(join(root,'valid'))),{size:0})
    assert.deepEqual(await firstValueFrom(api.getNewestFile$(join(root,'valid'))),
      {path:join(root,'valid'),name:'valid',modificationTime:0})
  }

  // A worker override has a typed, cold, size-only channel. It must detach on
  // unsubscribe, preserve provider errors, and never start a foreign scan.
  const workerStreams:Subject<number>[]=[]
  const withWorker=new Npkill({fileWorkerService:{getSize:(stream,path)=>{
    assert.equal(path,regular)
    workerStreams.push(stream)
  }}})
  const coldSize=withWorker.getSize$(regular)
  assert.equal(workerStreams.length,0)
  const cancelled=coldSize.subscribe()
  assert(workerStreams[0].observed)
  cancelled.unsubscribe()
  assert(!workerStreams[0].observed)
  const failedSize=firstValueFrom(coldSize)
  workerStreams[1].error(Error('size unavailable'))
  await assert.rejects(failedSize,/size unavailable/)
  const sizeWithBoth=new Npkill({fileWorkerService:{getSize:()=>assert.fail('fileService must win')},fileService:{
    isValidRootFolder:()=>({isValid:true}),listDir:()=>of(),isDangerous:()=>({isSensitive:false}),
    stopScan:()=>{},getSize:()=>of(9),getRecentModificationInDir:async()=>null
  }})
  assert.deepEqual(await firstValueFrom(sizeWithBoth.getSize$(regular)),{size:9})

  // Injected logger remains the only source, with no duplicate emissions.
  const loggerEntries=new ReplaySubject<LogEntry>()
  const append=(level:LogEntry['level'],message:string)=>loggerEntries.next({level,message,timestamp:Date.now()})
  const custom=new Npkill({logger:{info:m=>append('info',m),error:m=>append('error',m),getEntries$:()=>loggerEntries}})
  const customLogs=logs(custom)
  assert.equal(customLogs.entries.length,1)
  await firstValueFrom(custom.delete$(regular,{dryRun:true}))
  assert.equal(customLogs.entries.length,2)
  customLogs.sub.unsubscribe()

  // Reentrant logger actions must not invert history order.
  const reentrant=new Npkill({fileService:{
    isValidRootFolder:()=>({isValid:true}),listDir:()=>of<string>(),isDangerous:()=>({isSensitive:false}),
    getSize:()=>of(1),getRecentModificationInDir:async()=>null,delete:async()=>false,stopScan:()=>{}
  }})
  const ordered:LogEntry[]=[]
  let once=false
  const reentrantLogs=reentrant.getLogs$().subscribe(entry=>{
    ordered.push(entry)
    if(!once){once=true;reentrant.stopScan()}
  })
  const snapshot=logs(reentrant)
  assert.deepEqual(ordered,snapshot.entries)
  reentrantLogs.unsubscribe()
  snapshot.sub.unsubscribe()
} finally {rmSync(root,{recursive:true,force:true})}

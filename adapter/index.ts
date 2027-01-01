// Public type contracts adapted from npkill 1.0.0. See ../docs/NOTICE.md.
import {execFile,spawn} from 'node:child_process'
import {createInterface} from 'node:readline'
import {basename, dirname, join, resolve} from 'node:path'
import {accessSync, constants as fsConstants, statSync, mkdtempSync, writeFileSync, rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {Observable, Subject, ReplaySubject, EMPTY, defer, from, of, map, filter, take, takeUntil, tap, finalize, catchError} from 'rxjs'
/**
 * A directory to find, by name alone or with a rule.
 */
export type TargetDefinition = string | TargetRule;

/**
 * Finds a directory by name, optionally requiring entries around it.
 * Rules with the same target are alternatives.
 */
export interface TargetRule {
  /** Name of the target. */
  readonly target: string;
  /** Names that must all exist next to the directory. */
  readonly nextTo?: readonly string[];
  /** Names that must all exist inside the directory. */
  readonly contains?: readonly string[];
}

/**
 * Analysis of the risk of deleting a target.
 */
export interface RiskAnalysis {
  /** Whether the target is considered sensitive or risky to delete. */
  isSensitive: boolean;
  /** Human-readable reason for the risk assessment. */
  reason?: string;
}

/**
 * Represents a target found during the scan process.
 */
export interface ScanResult {
  /** Absolute path to the found target. */
  path: string;
  /** Optional risk analysis for the target. */
  riskAnalysis?: RiskAnalysis;
}

/**
 * Configuration options for a scan.
 */
export interface ScanOptions {
  /** Directory names or rules. Must contain at least one target. */
  targets: readonly TargetDefinition[];
  /** Array of directory patterns to exclude from the scan, relative to the scan root unless absolute. */
  exclude?: string[];
  /**
   * Whether to skip the folders that rarely hold projects, like `.git` or
   * `.nvm`. Default: true. Set it to false to look inside them too.
   */
  useDefaultIgnore?: boolean;
  /** Whether to perform risk analysis on the found targets. Default: true. */
  performRiskAnalysis?: boolean; // Default: true
  // maxConcurrentScans?: number; // Need to implement this.
}

/**
 * Result of a size calculation.
 */
export interface GetSizeResult {
  /** Space used on disk, in bytes. */
  size: number;
}

/**
 * Information about the most recently modified file in a directory.
 */
export interface GetNewestFileResult {
  /** Full path to the newest file. */
  path: string;
  /** Name of the newest file. */
  name: string;
  /** Last modification of the file, in milliseconds since the Unix epoch. */
  modificationTime: number;
}

/**
 * Options for delete operations.
 */
export interface DeleteOptions {
  /** If true, simulate deletion without actually removing files. */
  dryRun?: boolean;
}

/**
 * Why a deletion failed.
 */
export interface DeleteError {
  /** Human-readable error message. */
  message: string;
  /** Error code if available. */
  code?: string;
}

/**
 * Result of a delete operation. Only failures carry an error.
 */
export type DeleteResult =
  | {
      /** Absolute path that was deleted. */
      path: string;
      success: true;
    }
  | {
      /** Absolute path that could not be deleted. */
      path: string;
      success: false;
      error: DeleteError;
    };
export interface LogEntry { level: 'info'|'warn'|'error'; message:string; timestamp:number }
export interface ValidateRootResult { isValid:boolean; invalidReason?:string }
export interface NpkillInterface {
  startScan$(path:string,options:ScanOptions):Observable<ScanResult>
  stopScan():void
  getSize$(path:string):Observable<GetSizeResult>
  getNewestFile$(path:string):Observable<GetNewestFileResult|null>
  delete$(path:string,options?:DeleteOptions):Observable<DeleteResult>
  getLogs$():Observable<LogEntry>
  validateRoot(path:string):ValidateRootResult
  getVersion():string
}
interface Services {
  binary?:string
  // Upstream's public Npkill methods do not consult custom stream/profile
  // registries. Accept these keys for construction, without invoking them.
  streamService?:object
  profilesService?:object
  searchStatus?:object
  fileWorkerService?:{
    getSize(stream:Subject<number>,path:string):void
    startScan?:unknown
    cancelScan?:unknown
    stopScan?:unknown
  }
  logger?:{info(s:string):void; error?(s:string):void; getEntries$():Observable<LogEntry>}
  fileService?:{
    isValidRootFolder(path:string):ValidateRootResult
    listDir(path:string,o:ScanOptions):Observable<string>
    isDangerous(path:string):RiskAnalysis
    stopScan():void
    getSize(path:string):Observable<number>
    getRecentModificationInDir(path:string):Promise<GetNewestFileResult|null>
    // Accepted for structural compatibility. Slay never calls an injected remover.
    delete?(path:string):Promise<boolean>
  }
}

// A nonempty whitespace-only relative name can identify a real filesystem
// object. Do not trim the read name; keep empty/NUL input invalid, and
// leave the stricter mutation-path validation separate.
function absoluteReadPath(path:string) {
  if(typeof path !== 'string' || path === '' || path.includes('\0')) throw Error('Invalid path')
  return resolve(path)
}

function absolute(path:string) {
  if(typeof path !== 'string' || !path.trim() || path.includes('\0')) throw Error('Invalid path')
  return resolve(path)
}

// Windows path resolution can erase ambiguous components and reinterpret
// drive-relative, current-drive-rooted, UNC and device paths. Keep ordinary
// relative and drive-absolute deletion requests, but never silently rewrite
// a potentially different target. The native guard validates the resolved
// path again at the filesystem boundary.
function validateWindowsDeletionSpelling(path:string) {
  if(typeof path !== 'string' || !path.trim() || path.includes('\0')) throw Error('Invalid path')
  if(/^[\\/]/.test(path)) throw Error('Invalid Windows deletion path')
  const tail=/^[A-Za-z]:[\\/]/.test(path)?path.slice(3):path
  const reserved = /^(?:con|prn|aux|nul|clock\$|conin\$|conout\$|(?:com|lpt)[0-9¹²³])$/i
  for(const name of tail.split(/[\\/]/)) {
    if(!name.trim() || name==='.' || name==='..' || /[. ]$/.test(name) ||
       /[\x00-\x1f\x7f"*:<>?|]/.test(name) || /[\uD800-\uDFFF]/u.test(name) ||
       name.length>255 || reserved.test(name.split('.')[0].trim()) ||
       /^\.slay-[0-9a-f]{32}$/i.test(name))
      throw Error('Invalid Windows deletion path component')
  }
}

function scanOptions(input: ScanOptions): ScanOptions {
  // Capture only supported options, at subscription time. Unknown properties
  // may contain callbacks and are deliberately ignored.
  const options = structuredClone({
    targets: input?.targets,
    exclude: input?.exclude,
    useDefaultIgnore: input?.useDefaultIgnore,
    performRiskAnalysis: input?.performRiskAnalysis,
  })
  const name = (value: unknown) => {
    if(typeof value!=='string' || !value.trim() || ['.','..'].includes(value) || value.includes('\0'))
      throw Error('ScanOptions.targets requires non-empty directory names')
    if(/[*?[\]{}\/\\]/.test(value))
      throw Error('ScanOptions.targets names cannot use characters reserved for patterns')
  }
  if(!Array.isArray(options.targets) || !options.targets.length)
    throw Error('ScanOptions.targets must be a non-empty array')
  for(const target of options.targets) {
    if(typeof target === 'string') { name(target); continue }
    if(!target || typeof target !== 'object' || Array.isArray(target) ||
       Object.keys(target).some(k=>!['target','nextTo','contains'].includes(k)))
      throw Error('Invalid rule in ScanOptions.targets')
    name(target.target)
    for(const list of [target.nextTo,target.contains]) {
      if(list===undefined) continue
      if(!Array.isArray(list) || !list.length)
        throw Error('ScanOptions.targets rule requires non-empty nextTo/contains arrays')
      for(const item of list) name(item)
    }
  }
  if(options.exclude!==undefined && (!Array.isArray(options.exclude) || options.exclude.some(s=>typeof s!=='string'||!s.trim())))
    throw Error('ScanOptions.exclude must contain path strings')
  for(const key of ['useDefaultIgnore','performRiskAnalysis'] as const) {
    if(options[key]!==undefined && typeof options[key]!=='boolean') throw Error(`ScanOptions.${key} must be a boolean`)
  }
  return options
}

function failedDeletion(path:string,error:unknown):DeleteResult {
  const detail=error as {message?:unknown,code?:unknown}|null|undefined
  return {path,success:false,error:{
    message:typeof detail?.message==='string'?detail.message:String(error),
    ...(typeof detail?.code==='string'?{code:detail.code}:{})
  }}
}

export class Npkill implements NpkillInterface {
  private entries: LogEntry[] = []
  private logUpdates = new Subject<void>()
  private activeScan?: {stop:ReplaySubject<void>; stopped:boolean}
  constructor(private services:Services = {}) {
    if(services.searchStatus!==undefined && !services.fileService && !services.fileWorkerService)
      throw Error('Custom searchStatus requires npkill worker-pool counters, which the native scanner does not expose')
    this.log(`Slay started! v${this.getVersion()}`)
  }
  private log(message:string, level:'info'|'error'='info') {
    const logger=this.services.logger
    if(logger) {
      if(level==='error' && logger.error) logger.error(message)
      else logger.info(message)
      return
    }
    this.entries.push({level,message,timestamp:Date.now()})
    this.logUpdates.next()
  }
  getVersion(){return '0.1.0'}
  getLogs$() {
    if(this.services.logger) return this.services.logger.getEntries$()
    return new Observable<LogEntry>(observer=>{
      let cursor=0
      const deliver=()=>{
        while(cursor<this.entries.length && !observer.closed) observer.next(this.entries[cursor++])
      }
      observer.add(this.logUpdates.subscribe(deliver))
      deliver()
    })
  }
  validateRoot(path:string):ValidateRootResult {
    if(this.services.fileService) return this.services.fileService.isValidRootFolder(path)
    let root:string
    // Explicit read-only API roots may be aliases; ordinary CLI and removal
    // guards do not inherit this allowance.
    try {
      root=absoluteReadPath(path)
      if(!statSync(root).isDirectory()) return {isValid:false,invalidReason:'The path must point to a directory.'}
    } catch { return {isValid:false,invalidReason:'The path does not exist.'} }
    try { accessSync(root,fsConstants.R_OK|fsConstants.X_OK) }
    catch { return {isValid:false,invalidReason:'Cannot read the specified path.'} }
    return {isValid:true}
  }
  private execute<T>(args:string[]) {
    return new Observable<T>(observer=>{
      const child=spawn(this.services.binary ?? process.env.SLAY_BIN ?? 'slay', args, {stdio:['ignore','pipe','pipe']})
      let error=''
      child.stderr.on('data',data=>{error+=data})
      child.on('error',err=>observer.error(err))
      const lines=createInterface({input:child.stdout})
      lines.on('line',line=>{
        try { observer.next(JSON.parse(line) as T) } catch(err) { observer.error(err) }
      })
      child.on('close',code=>code===0?observer.complete():observer.error(Error(error || 'Native process failed')))
      return ()=>{lines.close(); if(child.exitCode===null) child.kill()}
    })
  }
  // Unlike scan NDJSON, a measurement is a single result. In particular,
  // firstValueFrom must not see provisional stdout before a failure on exit.
  private readOne<T>(operation:'size'|'newest', path:string, decode:(value:unknown)=>T) {
    return new Observable<T>(observer=>{
      const child=execFile(this.services.binary ?? process.env.SLAY_BIN ?? 'slay',
        ['--internal-v1',operation,path],{encoding:'utf8',maxBuffer:1024*1024},
        (error,stdout,stderr)=>{
          if(error) {
            observer.error(stderr.trim()?Object.assign(Error(stderr.trim()),{code:error.code}):error)
            return
          }
          let value:T
          try { value=decode(JSON.parse(stdout)) }
          catch {observer.error(Error(`Invalid native ${operation} response`));return}
          observer.next(value)
          observer.complete()
        })
      return ()=>{if(child.exitCode===null && child.signalCode===null) child.kill()}
    })
  }
  private executeRemoval(path:string):Observable<DeleteResult> {
    // Removal is a one-result command, unlike a streaming scan. Wait for
    // both streams and the exit status so recovery diagnostics are not lost
    // when stdout arrives before stderr. Invoke only the trusted native binary.
    return new Observable(observer=>{
      const child=execFile(this.services.binary ?? process.env.SLAY_BIN ?? 'slay',
        ['--internal-v1','remove',path],{encoding:'utf8',maxBuffer:64*1024},
        (error,stdout,stderr)=>{
          const diagnostic=stderr.trim()
          if(error) {
            observer.next(failedDeletion(path,{message:diagnostic||'Native removal process failed',code:error.code}))
          } else {
            let removed:unknown
            try {removed=JSON.parse(stdout)} catch {}
            observer.next(removed===true
              ?{path,success:true}
              :failedDeletion(path,Error(diagnostic||(removed===false?'Removal refused':'Invalid native removal response'))))
          }
          observer.complete()
        })
      return ()=>{if(child.exitCode===null && child.signalCode===null) child.kill()}
    })
  }
  startScan$(path:string,o:ScanOptions):Observable<ScanResult> {
    return defer(()=>{
      if(this.activeScan) throw Error('A scan is already running on this instance')
      const options=scanOptions(o)
      const root=absoluteReadPath(path)
      const validation=this.validateRoot(root)
      if(!validation.isValid) throw Error(`Cannot scan ${root}. ${validation.invalidReason??'Invalid root'}`)
      const run={stop:new ReplaySubject<void>(1),stopped:false}
      this.activeScan=run
      const release=()=>{if(this.activeScan===run) this.activeScan=undefined}
      const start=Date.now()
      return defer(()=>{
        this.log('Scan started in '+root)
        if(run.stopped) return EMPTY
        const file=this.services.fileService
        const analyze=options.performRiskAnalysis!==false
        if(file) return file.listDir(root,options).pipe(map(path=>analyze?{path,riskAnalysis:file.isDangerous(path)}:{path}))
        const worker=this.services.fileWorkerService
        if(worker && (worker.startScan!==undefined || worker.stopScan!==undefined || worker.cancelScan!==undefined))
          throw Error('Custom fileWorkerService.startScan/cancelScan/stopScan is unsupported: discovery and risk checks belong to the native scanner')
        const tmp=mkdtempSync(join(tmpdir(),'slay-'))
        const config=join(tmp,'.npkillrc')
        try {
          writeFileSync(config,JSON.stringify({profiles:{api:{description:'adapter',targets:options.targets}},exclude:options.exclude??[]}))
        } catch(e) {rmSync(tmp,{recursive:true}); throw e}
        const args=['--internal-v1','scan',root,config,options.useDefaultIgnore===false?'all':'default']
        return this.execute<{result:ScanResult}>(args).pipe(
          map(({result})=>analyze?{path:result.path,riskAnalysis:result.riskAnalysis}:{path:result.path}),
          finalize(()=>rmSync(tmp,{recursive:true,force:true})))
      }).pipe(
        filter(()=>!run.stopped),
        tap(r=>this.log('Target found: '+r.path)),
        takeUntil(run.stop),
        tap({
          complete:()=>{release(); this.log(run.stopped?'Scan stopped':`Search completed after ${(Date.now()-start)/1000}s`)},
          error:release,
        }),
        finalize(release),
      )
    })
  }
  stopScan(){
    const run=this.activeScan
    if(run?.stopped) return
    if(run) run.stopped=true
    try {
      this.log('Stopping scan...')
      // Logging can invoke a consumer callback which replaces the run.
      if(this.activeScan===run) this.services.fileService?.stopScan()
    } finally {run?.stop.next()}
  }
  private workerSize(worker:NonNullable<Services['fileWorkerService']>, path:string) {
    return new Observable<number>(observer=>{
      const stream=new Subject<number>()
      stream.subscribe(observer)
      worker.getSize(stream,path)
    })
  }
  getSize$(path:string) {
    return defer(()=>{
      const p=absoluteReadPath(path)
      this.log("Calculating size for "+p)
      const worker=this.services.fileWorkerService
      const custom=this.services.fileService?this.services.fileService.getSize(p):worker?this.workerSize(worker,p):undefined
      return (custom ?? this.readOne('size',p,value=>{
        if(typeof value!=='number' || !Number.isInteger(value) || value<0) throw Error()
        return value
      })).pipe(
        take(1), map(size=>({size})), tap(({size})=>this.log(`Size of ${p}: ${size} bytes`)))
    })
  }
  getNewestFile$(path:string) {
    return defer(()=>{
      const p=absoluteReadPath(path)
      this.log("Calculating last mod. of "+p)
      const result=this.services.fileService
        ?from(this.services.fileService.getRecentModificationInDir(p))
        :this.readOne('newest',p,value=>{
          if(value===null) return null
          if(typeof value!=='object' || !('path' in value) || typeof value.path!=='string' || !value.path ||
             !('modificationTime' in value) || typeof value.modificationTime!=='number' || !Number.isInteger(value.modificationTime)) throw Error()
          return {path:value.path,name:basename(value.path),modificationTime:value.modificationTime}
        })
      return result.pipe(tap(r=>{if(r) this.log(`Last mod. of ${p}: ${r.modificationTime}`)}))
    })
  }
  delete$(path:string,o:DeleteOptions={}):Observable<DeleteResult> {
    return defer(()=>{
      // resolve() removes dot components and can change the selected object.
      // Reject those components in the spelling supplied to this operation,
      // before deriving a path for even a simulated or injected request.
      const separator=process.platform==='win32'?/[\\/]/:'/'
      if(typeof path==='string' && path.split(separator).some(part=>part==='.' || part==='..'))
        throw Error('Invalid deletion request: dot path components are not allowed')
      if(process.platform==='win32') validateWindowsDeletionSpelling(path)
      const p=absolute(path)
      if(dirname(p)===p || !o || typeof o!=='object' || Array.isArray(o) ||
         Object.keys(o).some(k=>k!=='dryRun') || (o.dryRun!==undefined && typeof o.dryRun!=='boolean')) throw Error('Invalid deletion request')
      const dryRun=o.dryRun===true
      this.log(`Delete request ${p}${dryRun?' (dry run)':''}`)
      if(dryRun) return of<DeleteResult>({path:p,success:true})
      // A replacement filesystem/worker describes fixture reads, not
      // authorization. Do not dispatch to its remover or unexpectedly use the
      // real native filesystem when the caller supplied a replacement.
      const result=this.services.fileService || this.services.fileWorkerService
        ?of(failedDeletion(p,{code:'ENOTSUP',message:'Live removal is unavailable with an injected file or worker service'}))
        :this.executeRemoval(p)
      return result.pipe(
        catchError(e=>of(failedDeletion(p,e))),
        tap(r=>{
          if(r.success) this.log(`Removed ${p}`)
          else this.log(`Failed to delete ${p}: ${r.error.message}`,'error')
        }))
    })
  }
}

// Public type contracts adapted from npkill 1.0.0. See ../docs/NOTICE.md.
import {spawn} from 'node:child_process'
import {createInterface} from 'node:readline'
import {basename, dirname, join, resolve} from 'node:path'
import {statSync, mkdtempSync, writeFileSync, rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {Observable, Subject, defer, from, of, map, take, takeUntil, tap, finalize, catchError} from 'rxjs'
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
  logger?:{info(s:string):void; getEntries$():Observable<LogEntry>}
  fileService?:{
    isValidRootFolder(path:string):ValidateRootResult
    listDir(path:string,o:ScanOptions):Observable<string>
    isDangerous(path:string):RiskAnalysis
    stopScan():void
    getSize(path:string):Observable<number>
    getRecentModificationInDir(path:string):Promise<GetNewestFileResult|null>
    delete(path:string):Promise<boolean>
  }
}

function absolute(path:string) {
  if(typeof path !== 'string' || !path.trim() || path.includes('\0')) throw Error('Invalid path')
  return resolve(path)
}

export class Npkill implements NpkillInterface {
  private logs = new Subject<LogEntry>()
  private stop = new Subject<void>()
  constructor(private services:Services = {}) {}
  private log(message:string) {
    this.services.logger?.info(message)
    this.logs.next({level:'info', message, timestamp:Date.now()})
  }
  getVersion(){return '0.1.0'}
  getLogs$(){return this.services.logger?.getEntries$() ?? this.logs.asObservable()}
  validateRoot(path:string):ValidateRootResult {
    if(this.services.fileService) return this.services.fileService.isValidRootFolder(path)
    try { if(statSync(absolute(path)).isDirectory()) return {isValid:true} } catch {}
    return {isValid:false,invalidReason:'Expected an accessible folder'}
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
  startScan$(path:string,o:ScanOptions):Observable<ScanResult> {
    return defer(()=>{
      const root=absolute(path)
      if(!this.validateRoot(root).isValid || !Array.isArray(o?.targets) || !o.targets.length) throw Error('Invalid scan')
      const name=(s:unknown)=>typeof s==='string' && !!s.trim() && !['.','..'].includes(s) && !/[\\/\x00]/.test(s)
      const target=(t:TargetDefinition)=>typeof t==='string'?name(t):t && name(t.target)
        && Object.keys(t).every(k=>['target','nextTo','contains'].includes(k))
        && [t.nextTo,t.contains].every(v=>v===undefined || Array.isArray(v) && v.length>0 && v.every(name))
      if(!o.targets.every(target) || [o.performRiskAnalysis,o.useDefaultIgnore].some(v=>v!==undefined && typeof v!=='boolean')
         || o.exclude!==undefined && (!Array.isArray(o.exclude)||o.exclude.some(s=>typeof s!=='string'||!s.trim()))) throw Error('Invalid scan options')
      const file=this.services.fileService
      this.log('Scanning '+root)
      if(file) return file.listDir(root,o).pipe(map(path=>o.performRiskAnalysis===false?{path}:{path,riskAnalysis:file.isDangerous(path)}))
      const tmp=mkdtempSync(join(tmpdir(),'slay-'))
      const config=join(tmp,'.npkillrc')
      try {
        writeFileSync(config,JSON.stringify({profiles:{api:{description:'adapter',targets:o.targets}},exclude:o.exclude??[]}))
      } catch(e) {rmSync(tmp,{recursive:true}); throw e}
      const args=['--json-stream','--no-stats','--include-sensitive','--config',config,'-d',root,'-p','api']
      if(o.useDefaultIgnore===false) args.push('--no-ignore-default')
      return this.execute<{result:ScanResult}>(args).pipe(
        map(({result})=>o.performRiskAnalysis===false?{path:result.path}:{path:result.path,riskAnalysis:result.riskAnalysis}),
        finalize(()=>rmSync(tmp,{recursive:true,force:true})))
    }).pipe(takeUntil(this.stop),tap(r=>this.log('Found '+r.path)))
  }
  stopScan(){this.stop.next();this.services.fileService?.stopScan()}
  getSize$(path:string) {
    return defer(()=>{
      const p=absolute(path)
      this.log("Size "+p)
      return this.services.fileService?.getSize(p) ?? this.execute<number>(['--internal-v1','size',p])
    }).pipe(take(1),map(size=>({size})))
  }
  getNewestFile$(path:string) {
    return defer(()=>{
      const p=absolute(path)
      this.log("Newest "+p)
      if(this.services.fileService) return from(this.services.fileService.getRecentModificationInDir(p))
      return this.execute<GetNewestFileResult|null>(['--internal-v1','newest',p]).pipe(map(r=>r && {...r,name:basename(r.path)}))
    })
  }
  delete$(path:string,o:DeleteOptions={}):Observable<DeleteResult> {
    return defer(()=>{
      const p=absolute(path)
      if(dirname(p)===p || ['.','..'].includes(basename(path)) || !o || typeof o!=='object' || Array.isArray(o) ||
         Object.keys(o).some(k=>k!=='dryRun') || ('dryRun' in o && typeof o.dryRun!=='boolean')) throw Error('Invalid deletion request')
      this.log("Delete request "+p)
      if(o.dryRun) return of<DeleteResult>({path:p,success:true})
      const file=this.services.fileService
      const result=file?from(file.delete(p)):this.execute<boolean>(['--internal-v1','remove',p])
      return result.pipe(map((ok):DeleteResult=>ok?{path:p,success:true}:{path:p,success:false,error:{message:'Removal refused'}}),
        catchError(e=>of<DeleteResult>({path:p,success:false,error:{message:String(e)}})))
    })
  }
}

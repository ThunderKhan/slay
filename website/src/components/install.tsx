"use client";
import { useState, useRef, useEffect, useSyncExternalStore } from "react";
import { Apple, Check, Copy as CopyIcon, Terminal, Grid2X2 } from "lucide-react";
const systems = ["macOS","Linux","Windows"];
const pin="db56fdbc991aa85445a0b4049c670cead0a8b240";
function detected(){return /Windows/i.test(navigator.userAgent)?2:/Linux/i.test(navigator.userAgent)&&!/Android/i.test(navigator.userAgent)?1:0}
let selected:number|undefined;
function system(){return selected??detected()}
function subscribe(fn:()=>void){window.addEventListener("install-change",fn);return()=>window.removeEventListener("install-change",fn)}
function choose(i:number){selected=i;window.dispatchEvent(new Event("install-change"))}
const server=()=>1;
const src="git clone --branch edith/slay-integration https://github.com/ThunderKhan/slay.git";
const command=(i:number)=>[src,"cd slay","git checkout --detach "+pin,"blood pkg fetch","git diff --exit-code -- package.lock",i===2?"blood build --frozen --release -o slay.exe":"blood build --frozen --release -o ./slay",i===2?".\\slay.exe --version":"./slay --version"].join("\n");
export function Copy({value,className=""}:{value:string;className?:string}) {
  const [copied,set]=useState(false), [error,setError]=useState(false), timer=useRef(0);
  useEffect(()=>()=>clearTimeout(timer.current),[]);
  async function copy(){try{await navigator.clipboard.writeText(value);setError(false);set(true);clearTimeout(timer.current);timer.current=window.setTimeout(()=>set(false),1800)}catch{setError(true)}}
  const Icon=copied?Check:CopyIcon;
  return <button type="button" onClick={copy} aria-label="Copy build commands" className={className} data-copied={copied||undefined}><Icon size={16}/><span aria-live="polite" className="grid max-[420px]:sr-only">{copied?"Copied":error?"Select text":"Copy"}</span><span className="sr-only" role="status">{error?"Copy failed. Select command text manually.":copied?"Commands copied.":""}</span></button>
}
export function Install({large=false}:{large?:boolean}) {
  const index=useSyncExternalStore(subscribe,system,server), os=useSyncExternalStore(subscribe,detected,server);
  const order=[os,...[0,1,2].filter(i=>i!==os)],cmd=command(index);
  return <div className={"flex w-full flex-col bg-site-graphite text-left text-site-cream "+(large?"overflow-clip rounded-[18px] pt-2":"gap-1.5 rounded-[16px] p-1.5")}>
    <div className="flex items-center justify-between gap-3 px-3 pt-2"><span className="font-site-mono text-[10px] tracking-wider text-site-grey">BUILD FROM SOURCE</span><span className="rounded bg-site-graphite-3 px-2 py-1 font-site-mono text-[10px] text-site-crimson">PREVIEW</span></div>
    <div role="tablist" aria-label="Operating system" className="flex min-h-11 items-center gap-0.5 pl-1">{order.map((i,j)=>{const Icon=[Apple,Terminal,Grid2X2][i];return <button key={i} type="button" role="tab" id={`slay-os-${large?"footer":"hero"}-${i}`} aria-controls={`slay-command-${large?"footer":"hero"}`} aria-selected={index===i} tabIndex={index===i?0:-1} className="inline-flex min-h-11 items-center gap-2 rounded-[8px] px-3 text-[14px] font-medium text-site-grey hover:text-white max-[420px]:gap-1 aria-selected:bg-site-graphite-3 aria-selected:text-white" onClick={()=>choose(i)} onKeyDown={e=>{const next=({ArrowRight:(j+1)%3,ArrowLeft:(j+2)%3,Home:0,End:2} as Record<string,number>)[e.key];if(next!==undefined){e.preventDefault();choose(order[next]);e.currentTarget.parentElement?.querySelectorAll("button")[next].focus()}}}><Icon size={16}/>{systems[i]}</button>})}</div>
    <div role="tabpanel" id={`slay-command-${large?"footer":"hero"}`} aria-labelledby={`slay-os-${large?"footer":"hero"}-${index}`} className="install-instruction bg-site-graphite-2 p-3 sm:p-4">
    <div className="flex items-center justify-between gap-3"><span className="font-site-mono text-[11px] text-site-grey">{index===2?"POWERSHELL · X86-64":index===0?"SHELL · ARM64":"SHELL · X86-64"}</span><Copy value={cmd} className="inline-flex min-h-10 flex-none items-center gap-2 rounded-[8px] bg-site-cobalt px-3 py-2 text-[14px] font-medium text-white hover:bg-site-cobalt-press motion-safe:data-copied:animate-[copied_300ms_ease-out]"/></div>
    <pre className="system-copy mt-3 font-site-mono text-[12px] sm:text-[13px]" tabIndex={0}><code>{cmd}</code></pre>
    </div>
    <p className="install-note px-3 pb-2 pt-1">{index===1?"Linux supports read-only scanning and guarded cleanup tested on disposable fixtures.":systems[index]+" supports read-only scanning; native removal is disabled."} Requires <a className="install-link" href="https://github.com/anomalyco/blood/releases/tag/v0.0.26">Blood 0.0.26</a> and Clang 16+. No published binary or package yet.</p>
  </div>
}
export function Closing(){return <section className="relative overflow-clip bg-site-cobalt py-[clamp(64px,8vw,110px)] text-white"><div aria-hidden className="wings closing"/><div className="site-wrap flex flex-col items-center text-center"><h2 className="text-site-close text-balance">It&apos;s your disk.<br/>Make room for what’s next.</h2><p className="mt-5 max-w-[40rem] text-site-lede text-site-cream">Build the preview, try a safe scan, and follow SLAY’s progress on GitHub. One-command release installation will follow verified binary distribution.</p><div className="mt-8 flex flex-wrap justify-center gap-3"><a href="#install" className="rounded-[9px] bg-site-cream px-5 py-3 font-medium text-site-ink hover:underline">Build from source ↑</a><a href="https://github.com/ThunderKhan/slay/pull/28" className="rounded-[9px] border border-site-cream px-5 py-3 font-medium hover:underline">Review the draft ↗</a></div></div></section>}
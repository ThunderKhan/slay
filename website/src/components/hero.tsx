import { Install } from "./install";
function Skyline() {
  // Adapt the clone's stepped-pixel transition to an original storage-block silhouette.
  const ridge = Array.from({length:180}, (_,x) => {
    const wave = Math.sin(x*0.11)*2.7 + Math.sin(x*0.31)*1.5;
    return Math.max(3, Math.round(6+wave+((x>48&&x<63)||(x>124&&x<141)?4:0)));
  });
  return <svg aria-hidden viewBox="0 0 1440 144" preserveAspectRatio="xMidYMax slice" className="mt-[clamp(44px,5vw,80px)] h-[max(76px,7vw)] w-full text-site-graphite">{ridge.map((height,x) => <path key={x} fill="currentColor" d={`M${x*8} ${144-8*height}h6v6h-6ZM${x*8} ${152-8*height}h8.1V144h-8.1Z`}/>)}</svg>;
}
export function Hero() {
  return <section className="relative flex flex-col bg-white pt-[clamp(56px,2rem+6.95vw,116px)]">
    <div className="wings" aria-hidden />
    <div className="site-wrap flex flex-col items-center text-center">
      <div className="native-pill">Development preview · Open source</div>
      <h1 className="mt-5 text-site-hero text-balance"><span className="inline-block">Reclaim your developer disk.</span><br/><span className="inline-block text-site-cobalt">Keep the code that matters.</span></h1>
      <p className="mt-[23px] max-w-[44rem] text-(length:--text-site-lede) leading-[28px] text-balance text-site-ink-2">Find forgotten dependencies, virtual environments and build artifacts. Review exactly what takes up space in a native terminal before deciding what to keep.</p>
      <div id="install" className="mt-[34px] w-[min(740px,100%)]"><Install /></div>
      <p className="mt-6 flex flex-wrap justify-center gap-2 text-[13px] text-site-ink-2"><span>Written in Blood</span><span>·</span><span>MIT licensed</span><span>·</span><span>Standalone binary, no Node.js required</span></p>
      <div className="mt-[clamp(42px,5vw,76px)] grid w-[min(850px,100%)] grid-cols-2 gap-2 sm:grid-cols-4">{[["node_modules","JavaScript"],[".venv","Python"],["target","Rust"],["build","Build outputs"]].map(([dir,label])=><div key={dir} className="rounded-[8px] border border-site-rule bg-site-paper px-3 py-3"><code className="font-site-mono text-[13px] text-site-cobalt">{dir}</code><p className="mt-1 text-[12px] text-site-ink-2">{label}</p></div>)}</div>
      <p className="mt-4 text-[12px] text-site-ink-2">Examples from SLAY’s 20 built-in ecosystem profiles.</p>
    </div><Skyline />
  </section>;
}
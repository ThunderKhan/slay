import Image from "next/image";
type BandProps = {
 id?: string;
  dark?: boolean;
  title?: React.ReactNode;
  sub?: string;
  children: React.ReactNode;
  top?: number;
  bottom?: number;
  space?: number;
  headingWidth?: number;
};
export function Band({
  id,
  dark = false,
  title,
  sub,
  children,
  top = 1,
  bottom = 1,
  space = 0.9091,
  headingWidth,
}: BandProps) {
  return (
    <section
      id={id}
      className={
        "relative " +
        (dark ? "bg-site-graphite text-white" : "bg-white text-site-ink")
      }
      style={{
        paddingBlock: `calc(var(--s-band-y) * ${top}) calc(var(--s-band-y) * ${bottom})`,
      }}
    >
      <div
        aria-hidden
        className={
          "pointer-events-none absolute inset-y-0 inset-x-[calc(50%-var(--s-content)/2-var(--s-rail))] hidden border-x md:block " +
          (dark
            ? "border-site-rule-dark text-site-mark-dark"
            : "border-site-rule text-site-mark")
        }
      >
        <i className="absolute -left-1 size-[7px] bg-current" />
        <i className="absolute -right-1 size-[7px] bg-current" />
      </div>
      <div className="site-wrap">
        {title && (
          <div
            className="flex flex-wrap items-end justify-between gap-x-10 gap-y-4 lg:flex-nowrap"
            style={{
              marginBottom: `calc(clamp(32px,1.5rem + 2vw,56px) * ${space})`,
            }}
          >
            <h2
              className="text-site-h2 text-balance"
              style={{ maxWidth: headingWidth }}
            >
              {title}
            </h2>
            {sub && (
              <p
                className={
                  "max-w-[26.25rem] flex-[0_1_26.25rem] text-site-lede text-pretty " +
                  (dark ? "text-site-grey" : "text-site-ink-2")
                }
              >
                {sub}
              </p>
            )}
          </div>
        )}
        {children}
      </div>
    </section>
  );
}

const facts=[["20","ecosystem profiles"],["3","native scan platforms"],["MIT","open-source license"],["Local","no cloud scan needed"]];
export function Preview(){return <Band dark id="preview" title="The workbench, not a dashboard." sub="Review the actual folders, their disk allocation and last activity. The katana terminal shows real output, not a simulated product screen."><figure className="shot-wrap"><Image src="/assets/terminal.svg" unoptimized alt="Native SLAY dry-run terminal with crimson katana, status bar, rows of disposable developer folders, selected result and keyboard legend" width={1368} height={674}/><figcaption className="terminal-label flex flex-wrap justify-between gap-2 px-3 py-4"><span>Actual native capture · generated folders · 120 × 40</span><a className="text-site-cream underline" href="https://github.com/ThunderKhan/slay/blob/edith/slay-integration/docs/TERMINAL_THEME.md#the-katana-browser">Keyboard controls ↗</a></figcaption></figure><div className="stat-grid mt-6">{facts.map(([value,label])=><div key={label}><strong className="block text-[30px] font-medium leading-none tracking-tight text-site-cream">{value}</strong><span className="mt-2 block text-[13px] text-site-grey">{label}</span></div>)}</div></Band>}
export function Workflow(){return <Band id="workflow" title="Find first. Remove only what you choose." sub="Discovery, inspection, and authorization are separate. A match identifies a candidate; it never authorizes deletion."><div className="slay-card-grid">{[["01","Find the waste.","Discover caches, dependencies and build outputs with ecosystem profiles, custom targets and exclusions."],["02","Review the details.","Filter by path, check allocation and last activity, and select the exact candidate folders."],["03","Keep control.","Preview cleanup on Linux in dry-run mode. Explicitly approved removal is guarded; uncertain targets are refused."]].map(([n,t,d])=><article key={n} className="slay-card"><span className="font-site-mono text-site-cobalt">/ {n}</span><h3>{t}</h3><p>{d}</p></article>)}</div></Band>}
export function Benchmarks(){return <Band dark id="benchmarks" title="Fast by design. Measured in the open." sub="Predeclared, paired Linux CLI experiment: 960 runs on two hosted Linux runners, across three disposable workload shapes, two stat modes and two cache states. All 104,960 candidate observations matched."><div className="rounded-[13px] border border-site-rule-dark bg-site-graphite-2 p-5 sm:p-8"><div className="mb-6 flex flex-wrap justify-between gap-2"><h3 className="text-site-h3">Discovery + size + age</h3><span className="font-site-mono text-[12px] text-site-grey">Runner 1 · 64 projects · median · warm full-stat</span></div>{[["SLAY","2.81 ms","1.19%","#F04A55"],["npkill","237.02 ms","100%","#C7B6B2"]].map(([name,value,width,color])=><div key={name} className="bench-row my-5 font-site-mono text-[13px]"><span>{name}</span><div className="bar-track"><div className="bar-fill" style={{width,background:color}}/></div><strong className="text-right">{value}</strong></div>)}<p className="mt-5 border-t border-site-rule-dark pt-5 text-[13px] text-site-grey">Paired median completion difference: 234.04 ms (95% within-run bootstrap interval 230.30–242.87 ms). Median peak RSS: SLAY 3,220 KiB vs npkill 188,126 KiB. Independent replication on runner 2: 2.75 ms vs 227.12 ms (paired difference 224.22 ms; 95% interval 221.24–227.29). Both runs use generated folders and report end-to-end completion, not universal or controlled cold-device performance.</p><a className="mt-3 inline-block text-[13px] text-site-cream underline" href="https://github.com/ThunderKhan/slay/blob/a491fd4b7fbc7973a43972bf1c0298813acc130d/docs/evidence/T014_STUDY_RESULTS.md">Protocol and full report ↗</a><a className="ml-4 mt-3 inline-block text-[13px] text-site-cream underline" href="https://github.com/ThunderKhan/slay/blob/a491fd4b7fbc7973a43972bf1c0298813acc130d/docs/evidence/T014_STUDY_RESULTS.md">Both raw archives ↗</a></div></Band>}
export function Platforms(){return <Band id="platforms" title="Three platforms. Clear boundaries." sub="All seven CI and install jobs passed on the verified integration candidate. Passing a scan does not establish safe native removal."><div className="slay-card-grid">{[["LINUX · X86-64","Guarded cleanup","Native scanning and guarded removal verified on disposable fixtures."],["MACOS · ARM64","Scan only","Native scanning and terminal checks passed. Native removal is intentionally disabled."],["WINDOWS · X86-64","Scan only","Native scanning and console checks passed. Native removal is intentionally disabled."]].map(([label,title,desc])=><article key={label} className="slay-card"><span className="font-site-mono text-[11px] text-site-ink-2">{label}</span><h3>{title}</h3><p>{desc}</p><span className="mt-5 inline-flex rounded-[5px] border border-[#cbdaca] bg-[#e7eee3] px-2 py-1 font-site-mono text-[11px] text-[#31583b]">✓ Scan verified</span></article>)}</div><div className="mt-5 flex flex-wrap gap-5 text-[13px] text-site-ink-2"><a className="underline hover:text-site-cobalt" href="https://github.com/ThunderKhan/slay/actions/runs/52903355843">CI results ↗</a><a className="underline hover:text-site-cobalt" href="https://github.com/ThunderKhan/slay/actions/runs/52903355871">Installer rehearsal ↗</a><a className="underline hover:text-site-cobalt" href="https://github.com/ThunderKhan/slay/pull/28">Draft pull request ↗</a></div></Band>}

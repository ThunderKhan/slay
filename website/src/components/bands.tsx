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
export function Preview(){return <Band dark id="preview" title="The workbench, not a dashboard." sub="Review the actual folders, their disk allocation and last activity. The katana terminal shows real output, not a simulated product screen."><figure className="shot-wrap"><img src="/assets/terminal.svg" alt="Native SLAY dry-run terminal with crimson katana, status bar, rows of disposable developer folders, selected result and keyboard legend" width="1368" height="674"/><figcaption className="terminal-label flex flex-wrap justify-between gap-2 px-3 py-4"><span>Actual native capture · generated folders · 120 × 40</span><a className="text-site-cream underline" href="https://github.com/ThunderKhan/slay/blob/edith/slay-integration/docs/TERMINAL_THEME.md#the-katana-browser">Keyboard controls ↗</a></figcaption></figure><div className="stat-grid mt-6">{facts.map(([value,label])=><div key={label}><strong className="block text-[30px] font-medium leading-none tracking-tight text-site-cream">{value}</strong><span className="mt-2 block text-[13px] text-site-grey">{label}</span></div>)}</div></Band>}
export function Workflow(){return <Band id="workflow" title="Find first. Remove only what you choose." sub="Discovery, inspection, and authorization are separate. A match identifies a candidate; it never authorizes deletion."><div className="slay-card-grid">{[["01","Find the waste.","Discover caches, dependencies and build outputs with ecosystem profiles, custom targets and exclusions."],["02","Review the details.","Filter by path, check allocation and last activity, and select the exact candidate folders."],["03","Keep control.","Preview cleanup on Linux in dry-run mode. Explicitly approved removal is guarded; uncertain targets are refused."]].map(([n,t,d])=><article key={n} className="slay-card"><span className="font-site-mono text-site-cobalt">/ {n}</span><h3>{t}</h3><p>{d}</p></article>)}</div></Band>}
export function Benchmarks(){return <Band dark id="benchmarks" title="Fast by design. Measured in the open." sub="Earlier hosted Linux measurements on the same 64 generated candidate folders. The comparison checked paths, allocation, age and risk flags before accepting timings."><div className="rounded-[13px] border border-site-rule-dark bg-site-graphite-2 p-5 sm:p-8"><div className="mb-6 flex flex-wrap justify-between gap-2"><h3 className="text-site-h3">Discovery + size + age</h3><span className="font-site-mono text-[12px] text-site-grey">Median · warm repeat</span></div>{[["SLAY","2.75 ms","1.22%","#F04A55"],["npkill","225.51 ms","100%","#C7B6B2"]].map(([name,value,width,color])=><div key={name} className="bench-row my-5 font-site-mono text-[13px]"><span>{name}</span><div className="bar-track"><div className="bar-fill" style={{width,background:color}}/></div><strong className="text-right">{value}</strong></div>)}<p className="mt-5 border-t border-site-rule-dark pt-5 text-[13px] text-site-grey">Synthetic first-touch and warm-repeat measurements are not controlled cold-cache or real-disk cleanup evidence. A broader repeated-run study is underway.</p><a className="mt-3 inline-block text-[13px] text-site-cream underline" href="https://github.com/ThunderKhan/slay/tree/edith/slay-integration#measured-evidence">Method and raw results ↗</a></div></Band>}
export function Platforms(){return <Band id="platforms" title="Three platforms. Clear boundaries." sub="All seven CI and install jobs passed on the verified integration candidate. Passing a scan does not establish safe native removal."><div className="slay-card-grid">{[["LINUX · X86-64","Guarded cleanup","Native scanning and guarded removal verified on disposable fixtures."],["MACOS · ARM64","Scan only","Native scanning and terminal checks passed. Native removal is intentionally disabled."],["WINDOWS · X86-64","Scan only","Native scanning and console checks passed. Native removal is intentionally disabled."]].map(([label,title,desc])=><article key={label} className="slay-card"><span className="font-site-mono text-[11px] text-site-ink-2">{label}</span><h3>{title}</h3><p>{desc}</p><span className="mt-5 inline-flex rounded-[5px] border border-[#cbdaca] bg-[#e7eee3] px-2 py-1 font-site-mono text-[11px] text-[#31583b]">✓ Scan verified</span></article>)}</div><div className="mt-5 flex flex-wrap gap-5 text-[13px] text-site-ink-2"><a className="underline hover:text-site-cobalt" href="https://github.com/ThunderKhan/slay/actions/runs/52903355843">CI results ↗</a><a className="underline hover:text-site-cobalt" href="https://github.com/ThunderKhan/slay/actions/runs/52903355871">Installer rehearsal ↗</a><a className="underline hover:text-site-cobalt" href="https://github.com/ThunderKhan/slay/pull/28">Draft pull request ↗</a></div></Band>}

import Link from "next/link";
import { Braces, Eye, ListTree } from "lucide-react";
import { Copy } from "./install";
import { Mark } from "./marks";

import { Regions, Reveal } from "./widgets";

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
      tabIndex={id ? -1 : undefined}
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
              className="min-w-0 text-site-h2 text-balance wrap-anywhere"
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
const boot = [
  ["Native binary", "Blood; no Node runtime"],
  ["20 profiles", "Built-in folder rules"],
  ["Custom targets", "Specify names and exclusions"],
  ["Machine output", "JSON and NDJSON"],
];
export function Setup() {
  return (
    <Band id="workflow" title="Scan. Review. Keep control." bottom={1.0714}>
      <Reveal className="setup-grid grid grid-cols-1 gap-px border border-site-rule bg-site-rule min-[760px]:grid-cols-2 min-[1100px]:-mx-px min-[1100px]:grid-cols-6 min-[1100px]:grid-rows-[minmax(380px,auto)_minmax(300px,auto)_minmax(128px,auto)]">
        <div className="@container bg-site-graphite text-white min-[760px]:col-span-2">
          <h3 className="text-site-h3 text-balance">
            Start with a dry run.
          </h3>
          <pre className="rounded-[10px] bg-site-graphite-2 px-(--pad) py-[18px] font-site-mono text-[length:clamp(13px,calc((100cqw-2*var(--pad))/27),14.5px)] leading-[1.5] tracking-normal whitespace-pre-wrap wrap-anywhere [--pad:14px] sm:[--pad:20px]">
            <span translate="no">{`$ slay --version
v0.1.0

$ slay --dry-run
`}</span>
            <span className="text-site-grey"># Inspect matches in your terminal.</span>
            {`
# Navigate with arrows or j / k.
# Select only what you intend.
# Preview the cleanup.
# Press q to leave.
`}
          </pre>
        </div>
        <div className="bg-white min-[760px]:col-span-2">
          <h3 className="text-site-h3 text-balance">
            Preview support by platform.
          </h3>
          <Regions />
        </div>
        <div className="bg-white min-[1100px]:col-span-2">
          <h3 className="text-site-h4">Choose your search scope.</h3>
          <div className="flex flex-col gap-3 rounded-[8px] border border-site-rule px-[18px] py-4 font-site-mono text-[14px]/[21px] tracking-normal whitespace-pre-wrap break-words">
            <p>
              <span translate="no">$ slay --dry-run -d ./demo</span>
              <br />
              <span className="text-site-ink-2">Search only the chosen directory.</span>
            </p>
            <p>
              <span translate="no">$ slay --dry-run -p node,python</span>
              <br />
              <span className="text-site-ink-2">Scan using Node and Python folder rules.</span>
            </p>
            <div className="mt-0.5 w-full min-w-0 max-w-64">
              <div className="flex gap-[4px]">
                {Array.from({ length: 20 }, (_, i) => (
                  <i key={i} className={"aspect-square min-w-0 flex-1 " + (i < 2 ? "bg-site-cobalt" : "border border-site-mark")} />
                ))}
              </div>
              <p className="mt-1.5 flex flex-wrap justify-between gap-x-[4px] gap-y-[2px] text-[13px]/[18px] text-site-ink-2">
                0<b className="min-w-0 break-words text-center text-site-ink">2 selected</b>20
              </p>
            </div>
          </div>
        </div>
        <div className="bg-site-cobalt text-white min-[1100px]:col-span-2">
          <h3 className="text-site-h4 text-balance">
            Filter by project modification age.
          </h3>
          <div className="flex flex-col gap-2.5">
            <div className="flex w-full max-w-[309px] flex-col gap-2.5" aria-hidden="true">
              <div className="grid grid-cols-[repeat(24,minmax(0,10px))] gap-[3px]">
                {Array.from({ length: 24 }, (_, i) => (
                  <i
                    key={i}
                    className={
                      "h-[22px] border-[1.5px] " + (i >= 12 ? "bg-white" : "")
                    }
                  />
                ))}
              </div>
              <p className="relative h-[18px] font-site-mono text-[13px]/[18px] tracking-normal">
                {["0", "30", "60", "90", "120", "150", "180"].map((t, i) => (
                  <span
                    key={t}
                    className={"absolute " + (i === 0 ? "" : i === 6 ? "-translate-x-full" : "-translate-x-1/2")}
                    style={{ left: `${(i / 6) * 100}%` }}
                  >
                    {t}
                  </span>
                ))}
              </p>
            </div>
            <p className="mt-1 font-site-mono text-[14px]/[21px] tracking-normal">
              <span translate="no">$ slay --dry-run --older-than 90</span>
              <br />
              Find projects with no recorded changes in over 90 days.
            </p>
            <p className="mt-1.5 border-t border-white/35 pt-3 text-[14px]/[19px]">
              <b>Age is context, not permission.</b>
              <br />
              Age skips node_modules, .git, coverage and dist. Unknown ages are not zero.
            </p>
          </div>
        </div>
        <div className="bg-white min-[760px]:col-span-2">
          <h3 className="text-site-h4 text-balance">
            Skip directories you want to keep.
          </h3>
          <div className="font-site-mono text-[13.5px]/5 tracking-normal">
            <p className="flex items-baseline gap-[1ch]">
              <span aria-hidden="true" className="select-none">$</span>
              <code translate="no" className="min-w-0 max-w-[22ch] whitespace-pre-wrap wrap-anywhere [font:inherit]">slay --dry-run --exclude &quot;./keep&quot;</code>
            </p>
            <ul className="mt-3">
              {["./keep (excluded)", "./demo/node_modules", "./demo/.venv", "./demo/target"].map((d, i) => (
                <li
                  className="flex items-center gap-2 leading-[21px] text-site-ink-2"
                  key={d}
                >
                  <i
                    className={
                      "size-[9px] border " +
                      (i === 0
                        ? "bg-site-cobalt border-site-cobalt"
                        : "border-site-dim")
                    }
                  />
                  {d}
                </li>
              ))}
            </ul>
          </div>
        </div>
        <div className="bg-white min-[760px]:col-span-2">
          <h3 className="text-site-h4 min-[1100px]:basis-[320px]">
            Built for local workflows.
          </h3>
          <dl className="grid grid-cols-[repeat(auto-fill,minmax(min(150px,100%),1fr))] gap-x-7 gap-y-4 min-[1100px]:flex-1 min-[1100px]:grid-cols-4">
            {boot.map(([title, desc]) => (
              <div key={title}>
                <dt className="text-[14px]/[19px] font-semibold">{title}</dt>
                <dd className="mt-1 text-[14px]/5 text-site-ink-2">{desc}</dd>
              </div>
            ))}
          </dl>
        </div>
      </Reveal>
    </Band>
  );
}
const mini = [
  ["Keyboard", "Navigate without leaving the terminal."],
  ["Safety", "Review what would be removed before approving."],
  ["Age & size", "Review disk usage and project modification age."],
  ["Results", "See exact candidate folder paths."],
];
export function Miniatures() {
  return (
    <div className="mt-[39px] mb-6 border-t border-site-rule-dark pt-7">
      <h3 className="text-[17px]/[23px] font-semibold">
        Workflow illustrations (examples)
      </h3>
      <ul className="mt-5 grid grid-cols-1 gap-x-6 gap-y-7 min-[560px]:grid-cols-2 min-[1100px]:grid-cols-4">
        {mini.map(([title, caption], i) => (
          <li className="flex flex-col gap-1" key={title}>
            <div className="site-miniature-frame flex min-h-[156px] flex-col overflow-clip rounded-[10px] border border-[#dedede] bg-white font-app text-[12px]/[17px] tracking-normal text-[#1b1b1b]">
              <p className="flex h-7 shrink-0 items-center justify-between border-b border-[#e6e6e7] px-2.5 text-[#5c5c5e]">
                <span>
                  slay › <b className="font-medium text-[#1b1b1b]">{title}</b>
                </span>
                {i === 1 ? "Dry run" : i === 3 ? "Fixture" : ""}
              </p>
              {i === 0 ? (
                <>
                  <div className="flex-1 overflow-hidden bg-[#121213] p-2.5 font-site-mono text-white">
                    <span className="text-site-grey">slay · ./demo</span>
                    <br />
                    &gt; Review selected folder
                    <br />● Dry run enabled
                    <br />
                    <span className="text-site-grey">
                      　No changes made
                    </span>
                  </div>
                  <p className="flex flex-wrap gap-1 border-t border-site-rule px-2.5 py-2">
                    {["q", "↑", "↓", "/", "t", "Del"].map((k) => (
                      <kbd
                        key={k}
                        className="rounded border border-[#d3d3d3] bg-[#e1e1e2] px-1.5 font-app text-[11px]/4 font-medium"
                      >
                        {k}
                      </kbd>
                    ))}
                  </p>
                </>
              ) : i === 3 ? (
                <div className="px-3 py-2 text-[11px]/[17px]">
                  ./demo
                  {[
                    "alpha/node_modules",
                    "beta/.venv",
                    "gamma/target",
                    "delta/.next",
                    "sample/cache",
                  ].map((name, j) => (
                    <div
                      key={name}
                      className="flex items-center justify-between border-t border-site-rule"
                    >
                      <span>
                        <span className="mr-1 text-[#71717a]">
                          {j < 2 ? "◼" : "◻"}
                        </span>
                        {name}
                      </span>
                      {
                        [
                          "Node",
                          "Python",
                          "Rust",
                          "Node",
                          "Target",
                        ][j]
                      }
                    </div>
                  ))}
                </div>
              ) : i === 1 ? (
                <div className="flex flex-1 bg-[#ececed] p-2.5">
                  <div className="site-miniature-inset flex-1 overflow-clip rounded-[6px] border border-[#d3d3d3] bg-[#f4f4f5] text-[9px]/[11px] text-[#696972]">
                    <p className="flex h-[18px] items-center gap-1.5 bg-[#e4e4e7] px-1.5 text-site-line-dark">
                      ● ● ●
                      <span className="rounded-[3px] bg-white px-2 leading-3 font-medium">
                        slay --dry-run
                      </span>
                    </p>
                    <p className="px-2 pt-1.5 font-medium">
                      Selected project
                    </p>
                    <p className="px-2 pt-0.5 text-[14px]/[17px] font-semibold text-[#09090b]">
                      Preview only
                    </p>
                    <p className="mx-2 mt-1 flex h-6 items-center gap-1.5 text-[10px]">
                      <span className="size-2 bg-site-cobalt" />
                      Dry run · review before removal
                    </p>
                  </div>
                </div>
              ) : (
                <div className="flex flex-1 flex-col gap-1 px-3 py-1.5">
                  <p className="flex justify-between font-medium">
                    Measured folders
                    <span className="text-[11px] font-normal text-site-ink-2">
                      Sample
                    </span>
                  </p>
                  <table className="w-full table-fixed text-[11px]/[14px] tabular-nums">
                    <caption className="sr-only">
                      Sample from the captured dry run: measured folder size and project modification age in days.
                    </caption>
                    <colgroup>
                      <col className="w-[54%]" />
                      <col className="w-[23%]" />
                      <col className="w-[23%]" />
                    </colgroup>
                    <thead className="sr-only">
                      <tr><th>Folder</th><th>Size</th><th>Last modified</th></tr>
                    </thead>
                    <tbody>
                      {[
                        [".venv", "1 MB", "5 d"],
                        ["target", "2 MB", "12 d"],
                        ["dist", "1 MB", "7 d"],
                        [".next", "2 MB", "2 d"],
                        ["node_modules", "3 MB", "2 d"],
                      ].map(([name, size, age]) => (
                        <tr key={name}>
                          <th scope="row" className="break-words text-left font-normal">{name}</th>
                          <td className="text-right whitespace-nowrap">{size}</td>
                          <td className="text-right whitespace-nowrap text-site-ink-2">{age}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  <p className="flex justify-between text-[11px]/4 text-site-ink-2">
                    9 MB measured<span>5 folders</span>
                  </p>
                </div>
              )}
            </div>
            <h3 className="mt-2.5 text-[16px]/[22px] font-semibold">{title}</h3>
            <p className="text-[15px]/[22px] text-site-grey">{caption}</p>
          </li>
        ))}
      </ul>
    </div>
  );
}

const services = [
  ["Node.js", "node", "node_modules, .next and generated caches.", 0],
  ["Python", "python", "Virtual environments and bytecode caches.", 1],
  ["Java", "java", "Maven and Gradle build outputs.", 2],
  ["Rust", "rust", "Cargo's target folders with marker rules.", 3],
  ["C++", "cpp", "CMake intermediates and build folders.", 4],
  [".NET", "dotnet", "Recognized NuGet-backed obj folders.", 5],
  ["Dart", "dart", "Dart tools and project build outputs.", 6],
  ["Android", "android", "Gradle build outputs and native intermediates.", 7],
  ["Godot", "godot", "Godot editor/cache folders can contain local state or export credentials.", 8],
] as const;
function Command({ value, light = false }: { value: string; light?: boolean }) {
  return (
    <Copy
      value={value}
      command
      className={
        "inline-flex min-h-[34px] items-center gap-2 rounded-[7px] px-3 py-1.5 font-site-mono text-[14px]/5 tracking-normal " +
        (light ? "bg-site-pale [&_svg]:text-site-ink-2 hover:[&_svg]:text-site-ink" : "bg-site-graphite-3 [&_svg]:opacity-45 hover:[&_svg]:opacity-100")
      }
    />
  );
}
export function Agents() {
  return (
    <Band
      title={
        <>
          Use your tools
          <br />
          your way.
        </>
      }
      sub="Scan from your shell, or pipe structured results into scripts."
      bottom={1.0804}
      space={1.0606}
    >
      <div className="grid grid-cols-1 gap-px border border-site-rule bg-site-rule lg:grid-cols-[minmax(0,500fr)_minmax(0,659fr)] min-[1100px]:-mx-px min-[1100px]:grid-rows-[minmax(540px,auto)]">
        <div className="flex min-w-0 flex-col gap-5 bg-site-graphite p-[clamp(22px,1rem+1.12vw,32px)] text-white">
          <div>
            <h3 className="text-site-h4">From your terminal</h3>
            <p className="mt-2 text-[16px]/[23px] text-site-grey">
              Start with a disposable project. These commands only read or preview.
            </p>
          </div>
          <ul>
            {([
              ["Profiles", ListTree, "slay -p"],
              ["JSON", Braces, "slay --json --dry-run"],
              ["Dry run", Eye, "slay --dry-run"],
            ] as const).map(([agent, Icon, command]) => (
              <li
                key={agent}
                className="flex min-h-[52px] flex-wrap items-center gap-x-3 gap-y-2 border-site-rule-dark py-[9px] not-first:border-t sm:py-0"
              >
                <span className="flex w-[140px] items-center gap-3 text-[16px] font-medium">
                  <Icon className="size-5" strokeWidth={1.5} aria-hidden="true" />
                  {agent}
                </span>
                <Command value={command} />
              </li>
            ))}
          </ul>
          <pre translate="no" className="overflow-x-auto rounded-[8px] bg-site-graphite-2 px-4 py-3 font-site-mono text-[12.5px]/[19px] tracking-normal">{`$ slay --profiles
Available profiles
node   (default)
python
java
...
`}</pre>
          <div className="mt-auto flex flex-col items-start gap-3 border-t border-site-rule-dark pt-[18px]">
            <p className="text-site-grey">List every available option</p>
            <Command value="slay --help" />
          </div>
        </div>
        <div className="min-w-0 bg-white p-[clamp(22px,1rem+1.12vw,32px)]">
          <div className="mb-5 flex flex-wrap items-start justify-between gap-4">
            <div>
              <h3 className="text-site-h4">Choose which folders to scan</h3>
              <p className="mt-2 text-[16px]/[23px] text-site-ink-2">
                Built-in profiles match dependency, build and cache folders for tools like Node.js, Python and Java.
              </p>
            </div>
            <Command value="slay -p" light />
          </div>
          {["Languages and build tools", "Other tools and platforms"].map(
            (title, group) => (
              <div key={title} className={group ? "pt-[18px]" : ""}>
                <h4 className="pb-2 text-[13px]/[18px] font-medium text-site-ink-2">
                  {title}
                </h4>
                <ul>
                  {(group ? services.slice(5) : services.slice(0, 5)).map(
                    ([name, slug, desc, i]) => (
                      <li
                        key={slug}
                        className="grid min-h-[38px] grid-cols-[52px_minmax(0,150px)_minmax(0,1fr)] items-center gap-x-3.5 gap-y-1 border-t border-site-rule py-2 max-sm:grid-cols-[52px_1fr]"
                      >
                        <span className="flex gap-1.5">
                          <Mark index={i} className="size-5" />
                        </span>
                        <Link
                          href="https://github.com/ThunderKhan/slay/blob/57a1b92db217defad6b85bb2efaf85bf829ea79a/docs/contract.md"
                          className="font-semibold underline-offset-3 hover:underline"
                        >
                          {name}
                        </Link>
                        <span className="text-site-ink-2 max-sm:col-2">
                          {desc}
                        </span>
                      </li>
                    ),
                  )}
                </ul>
              </div>
            ),
          )}
        </div>
      </div>
    </Band>
  );
}
export function Security() {
  return (
    <Band bottom={1.0714}>
      <div className="grid grid-cols-1 gap-10 lg:grid-cols-[minmax(0,440fr)_minmax(0,640fr)] lg:gap-x-20">
        <div>
          <h2 className="min-w-0 text-site-h2 text-balance wrap-anywhere">
            A match is not permission to remove.
          </h2>
          <p className="mt-7 text-site-lede text-pretty text-site-ink-2">
            Scanning does not delete files. Linux has guarded cleanup. On macOS and Windows, remove only from trusted, user-owned idle local workspaces (fixed NTFS on Windows). Cleanup is permanent, can be partial, and cannot guarantee recovery after failures or concurrent changes.
          </p>
        </div>
        <div className="min-w-0">
          <div className="site-squircle-frame overflow-clip rounded-[12px] bg-site-graphite text-white">
            <p className="relative bg-site-graphite-2 py-[10.5px] text-center text-[12px]/[17px] text-site-grey">
              <span className="absolute left-4 text-site-line-dark">
                ●　●　●
              </span>
              slay: ./demo
            </p>
            <pre tabIndex={0} role="region" aria-label="Dry run safety example" className="overflow-x-auto px-[22px] py-5 font-site-mono text-[14px]/[22px] tracking-normal focus-visible:outline-offset-[-4px]">
              <span translate="no">{`$ slay --dry-run --directory ./demo\n`}</span>{`
# Review the selected project.
# Preview a cleanup action.
# An uncertain destination is refused.
`}
              <span className="text-site-grey">Dry run — no files removed</span>
            </pre>
          </div>
          <div className="mt-8 flex items-start gap-3.5 py-3.5 font-site-mono text-[14px]/5 tracking-normal wrap-anywhere">
            <i className="mt-1 size-3 shrink-0 bg-site-cobalt" />
            <div>
              Local filesystem, local decision
              <p className="mt-1.5 mb-[5px] flex flex-wrap gap-x-2.5 rounded-[7px] bg-site-pale px-3 py-2">
                <span className="text-site-ink-2">
                  Discovery → review → explicit approval
                </span>
                → platform-specific cleanup
              </p>
            </div>
          </div>
        </div>
      </div>
    </Band>
  );
}

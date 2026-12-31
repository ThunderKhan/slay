"use client";
import { Fragment, useId, useState } from "react";
import { Braces, List, Terminal } from "lucide-react";
import Image from "next/image";
const outputModes = [
  {
    id: "terminal",
    name: "Terminal",
    description: "Review matching folders in your terminal",
    Icon: Terminal,
    command: "slay --dry-run",
    Output: TerminalOutput,
    panelClass: "overflow-clip [--site-focus-ring:var(--site-focus-on-dark)]",
  },
  {
    id: "json",
    name: "JSON",
    description: "Read structured results in a script",
    Icon: Braces,
    command: "slay --dry-run --no-stats --json",
    Output: JsonOutput,
    panelClass: "overflow-auto",
  },
  {
    id: "json-stream",
    name: "JSON stream",
    description: "Read results line by line",
    Icon: List,
    command: "slay --dry-run --no-stats --json-stream",
    Output: JsonStreamOutput,
    panelClass: "overflow-clip",
  },
] as const;
function CommandTokens({ command }: { command: string }) {
  return command.split(" ").map((argument, i) => (
    <Fragment key={i}>
      {i > 0 && " "}
      <span className="inline-block whitespace-nowrap">{argument}</span>
    </Fragment>
  ));
}
function TerminalOutput() {
  return <div className="flex h-full items-center justify-center bg-site-graphite p-2"><Image src="/assets/terminal.svg" alt="SLAY dry run on disposable projects: scan complete, five matches and 9 MB measured; .next in web/site selected for review. No removal." width={1368} height={674} unoptimized className="h-full w-full object-contain"/></div>;
}
function JsonOutput() {
  return (
    <div className="h-full min-w-max bg-white px-[18px] py-4 text-[12px]/[20px] text-site-ink-2">
      <div className="mb-[10px]">
        <p className="flex gap-3">
          <b className="font-semibold text-site-ok">Read-only example</b> JSON · version 1
        </p>
        <p>Size and age not calculated (<code translate="no" className="font-site-mono">--no-stats</code>).</p>
      </div>
      <pre translate="no" className="font-site-mono text-[13px] tracking-normal text-site-dim">
        <span className="text-site-ink">{`{
  "version": 1,
  "results": [{
    "path": "/tmp/demo/project/node_modules",
    "size": null,
    "projectModificationTime": null,
    "riskAnalysis": {"isSensitive": false}
  }],
  "meta": {"resultsCount": 1, "runDuration": 0}
}`}</span>
      </pre>
    </div>
  );
}
function JsonStreamOutput() {
  return (
    <div className="h-full bg-white px-[18px] py-4 text-[12px]/[20px] text-site-ink-2">
      <p className="mb-[10px] flex gap-3">
        <b className="font-semibold text-site-ok">Read-only example</b> NDJSON · version 1
      </p>
      <pre translate="no" className="font-site-mono text-[13px] tracking-normal text-site-ink whitespace-pre-wrap break-all">{'{"version":1,"result":{"path":"/tmp/demo/project/node_modules","size":null,"projectModificationTime":null,"riskAnalysis":{"isSensitive":false}}}'}</pre>
      <p className="mt-3">One record per output line, wrapped here to fit. This example skips size and age calculations.</p>
    </div>
  );
}
export function Ports() {
  const [index, select] = useState(0);
  const tabsId = useId();
  const { Output, command, panelClass, id: modeId } = outputModes[index];
  return (
    <div className="grid grid-cols-1 gap-7 lg:grid-cols-[minmax(0,340px)_minmax(0,1fr)] lg:grid-rows-[auto_1fr] lg:gap-x-10 lg:gap-y-6">
      <div>
        <p className="flex items-center gap-2.5 pb-3.5 text-site-grey">
          <i className="size-[9px] bg-site-cobalt" />
          <b className="font-semibold text-white">SLAY</b> output modes
        </p>
        <ul className="border-t border-site-rule-dark">
          {outputModes.map(({ id, name, description, Icon }, i) => (
            <li className="border-b border-site-rule-dark" key={id}>
              <button
                aria-pressed={index === i}
                aria-labelledby={`${tabsId}-mode-${i}`}
                aria-describedby={`${tabsId}-description-${i}`}
                aria-controls={`${tabsId}-panel`}
                onClick={() => select(i)}
                className="group grid w-full grid-cols-[18px_1fr_auto] items-center gap-3.5 px-3.5 py-4 text-left text-site-grey hover:text-white aria-pressed:bg-site-graphite-2 aria-pressed:text-white"
              >
                <Icon
                  className="size-[18px] opacity-60 group-hover:opacity-100 group-aria-pressed:opacity-100"
                  strokeWidth={1.5}
                  aria-hidden="true"
                  focusable="false"
                />
                <span className="flex flex-col gap-0.5">
                  <b id={`${tabsId}-mode-${i}`} className="font-semibold leading-5">{name}</b>
                  <span id={`${tabsId}-description-${i}`} className="text-[13.5px]/[18px] text-site-grey">
                    “{description}”
                  </span>
                </span>
                <span aria-hidden="true" className="text-[26px]/none font-medium tracking-[-.02em] tabular-nums">
                  {String(i + 1).padStart(2, "0")}
                </span>
              </button>
            </li>
          ))}
        </ul>
      </div>
      <div className="@container min-w-0 self-start overflow-clip rounded-[12px] bg-white text-site-ink lg:col-start-2 lg:row-span-2">
        <div className="flex items-end gap-0.5 bg-[#ecedef] px-2 pt-2">
          <span className="flex gap-1.5 self-center px-1.5 pb-2 max-[420px]:hidden">
            {[1, 2, 3].map((i) => (
              <i key={i} className="size-2.5 rounded-full bg-site-pale-3" />
            ))}
          </span>
          <div
            role="tablist"
            aria-label="Example output modes"
            className="flex min-w-0 flex-1 gap-0.5 max-[540px]:flex-wrap @max-[20rem]:flex-wrap"
          >
            {outputModes.map(({ id, name }, i) => (
              <button
                key={id}
                role="tab"
                id={`${tabsId}-tab-${i}`}
                aria-controls={`${tabsId}-panel`}
                aria-selected={i === index}
                tabIndex={i === index ? 0 : -1}
                onClick={() => select(i)}
                onKeyDown={(e) => {
                  if (["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) {
                    e.preventDefault();
                    const count = outputModes.length;
                    const next = e.key === "Home" ? 0 : e.key === "End" ? count - 1 : (i + (e.key === "ArrowRight" ? 1 : count - 1)) % count;
                    select(next);
                    e.currentTarget.parentElement
                      ?.querySelectorAll("button")
                      [next].focus();
                  }
                }}
                className="group flex h-[34px] min-w-0 flex-[0_1_180px] items-center gap-2 rounded-t-[8px] px-3 text-[13px] text-site-ink-2 hover:text-site-ink aria-selected:bg-white aria-selected:text-site-ink max-[540px]:min-w-max max-[540px]:flex-[1_1_auto] max-[540px]:gap-[4px] max-[540px]:px-[6px] @max-[20rem]:min-w-max @max-[20rem]:flex-[1_1_auto] @max-[20rem]:gap-[4px] @max-[20rem]:px-[6px]"
              >
                <i className="size-[9px] flex-none bg-site-pale-3 group-aria-selected:bg-site-cobalt max-[540px]:size-[8px] @max-[20rem]:size-[8px]" />
                <span className="truncate">
                  {name}
                </span>
              </button>
            ))}
          </div>
        </div>
        <p className="flex h-[46px] items-center border-b border-site-rule px-2.5">
          <span className="flex h-[30px] w-full items-center rounded-[7px] bg-[#f1f2f4] px-3 text-[13px] font-medium min-w-0 leading-none">
            <span translate="no" className="min-w-0">
              <CommandTokens command={command} />
            </span>
          </span>
        </p>
        <div
          role="tabpanel"
          id={`${tabsId}-panel`}
          aria-labelledby={`${tabsId}-tab-${index}`}
          tabIndex={0}
          className={"@container h-[288px] focus-visible:outline-offset-[-4px] lg:h-[320px] " + panelClass}
        >
          <Output key={modeId} />
        </div>
      </div>
      <p className="flex flex-wrap items-center gap-x-3 gap-y-2.5 self-start text-[14px]/[20px] text-site-grey lg:col-start-1 lg:row-start-2">
        <span className="w-full">Try this on a disposable project</span>
        <code translate="no" className="inline-flex min-w-0 max-w-full items-center gap-2 rounded-[7px] bg-site-graphite-3 px-3 py-[7px] font-site-mono tracking-normal text-white">
          <span aria-hidden="true" className="pointer-events-none select-none text-site-dim">$</span>
          <span className="min-w-0">
            <CommandTokens command={command} />
          </span>
        </code>
        <span className="font-site-mono text-[13px] tracking-normal wrap-anywhere text-white">
          Local output only · no filesystem access from this website
        </span>
      </p>
    </div>
  );
}

"use client";
import { useState, useEffect, useRef } from "react";
import { Apple, Terminal, Grid2X2 } from "lucide-react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
// Separate observed 64-project/full-stat/warm strata; never pool hosts or builds.
const runs = [
  {
    label: "Native",
    revision: "57a1b92",
    shortHost: "EPYC",
    host: "AMD EPYC 9V45 · Azure",
    slayMs: 4.48,
    npkillMs: 231.49,
    report: "https://github.com/ThunderKhan/slay/blob/947fa6aeea3e02647142d3b7d1579ea2108e99c9/docs/evidence/T014_57A1B92_RESULTS.md",
  },
  {
    label: "Earlier",
    revision: "720ff8f",
    shortHost: "Xeon",
    host: "Intel Xeon 6975P-C · AWS",
    slayMs: 2.557431,
    npkillMs: 213.5399065,
    report: "https://github.com/ThunderKhan/slay/blob/33c31b01deb503d9884087199810944cb2e53577/docs/evidence/T014_STUDY_CURRENT.md",
  },
  {
    label: "Prior build",
    revision: "f31fe51",
    shortHost: "EPYC",
    host: "AMD EPYC 9V45 · Azure",
    slayMs: 4.5102205,
    npkillMs: 227.4266575,
    report: "https://github.com/ThunderKhan/slay/blob/1ac3ad12e51cd686d436b60c7e9c1498ebb7f07d/docs/evidence/T014_STUDY_INTEGRATED.md",
  },
  {
    label: "Study 1",
    revision: "828bc63",
    shortHost: "Xeon",
    host: "Intel Xeon 6973P-C · Azure",
    slayMs: 2.8110275,
    npkillMs: 237.017019,
    report: "https://github.com/ThunderKhan/slay/blob/a491fd4b7fbc7973a43972bf1c0298813acc130d/docs/evidence/T014_STUDY_RESULTS.md#first-run-conditions-and-provenance",
  },
  {
    label: "Study 2",
    revision: "912551c",
    shortHost: "Xeon",
    host: "Intel Xeon 6975P-C · AWS",
    slayMs: 2.7458265,
    npkillMs: 227.1246955,
    report: "https://github.com/ThunderKhan/slay/blob/a491fd4b7fbc7973a43972bf1c0298813acc130d/docs/evidence/T014_STUDY_RESULTS.md#replication-on-a-second-linux-runner",
  },
] as const;
export function Estimate() {
  const [index, pick] = useState(0);
  const run = runs[index];
  const { slayMs, npkillMs } = run;
  return (
    <div className="grid grid-cols-1 border border-site-pale-2 bg-white text-site-ink lg:grid-cols-[460fr_700fr] lg:border-0">
      <div className="px-[26px] pt-5 pb-4 max-sm:px-4 max-sm:py-5 lg:outline lg:-outline-offset-1 lg:outline-site-pale-2">
        <p className="flex justify-between gap-3 text-[14px]/[19px] font-medium text-site-ink-2">
          Run<span>SLAY median</span>
        </p>
        <ul className="-mx-2.5 mt-3 divide-y divide-site-rule">
          {runs.map(({ label, revision, shortHost, slayMs: median }, i) => (
            <li key={label}>
              <button
                aria-pressed={index === i}
                onClick={() => pick(i)}
                className="grid h-10 w-full grid-cols-[112px_minmax(0,1fr)_auto] content-center items-baseline px-2.5 text-left hover:bg-site-pale aria-pressed:bg-site-graphite aria-pressed:text-white max-[767px]:h-auto max-[767px]:min-h-11 max-[767px]:py-1.5 max-[360px]:grid-cols-[minmax(0,1fr)_auto] max-[360px]:gap-x-2 max-[360px]:gap-y-0.5"
              >
                <b className="font-medium max-[360px]:col-start-1 max-[360px]:row-start-1">{label}</b>
                <span
                  className={
                    "text-[13px]/[18px] max-[360px]:col-start-1 max-[360px]:row-start-2 " +
                    (index === i ? "text-site-pale-3" : "text-site-ink-2")
                  }
                >
                  {revision} · {shortHost}
                </span>
                <strong className="text-[16px] font-semibold tabular-nums max-[360px]:col-start-2 max-[360px]:row-start-1 max-[360px]:row-span-2 max-[360px]:self-center">
                  {median.toFixed(2)} ms
                </strong>
              </button>
            </li>
          ))}
        </ul>
      </div>
      <div className="flex flex-col justify-between gap-6 border-t border-site-pale-2 px-8 py-6 max-sm:px-4 max-sm:py-5 lg:border-t-0 lg:outline lg:-outline-offset-1 lg:outline-site-pale-2">
        <div aria-live="polite" aria-atomic="true">
          <p className="flex flex-wrap items-baseline gap-x-2.5 gap-y-0.5">
            <b className="font-semibold">
              {run.label} ({run.revision}): 64 projects, full-stat warm scan
            </b>
            <span className="text-[14px] text-site-ink-2">
              {run.host} · 4 vCPU
            </span>
          </p>
          <p className="mt-2 flex flex-wrap items-baseline gap-x-2.5 gap-y-1">
            <b className="text-[length:clamp(3rem,2.4rem+1.78vw,4rem)] leading-none font-medium tracking-[-.04em] tabular-nums">
              {slayMs.toFixed(2)}
            </b>
            <span className="text-xl text-site-ink-2 max-[360px]:text-base">ms SLAY median</span>
          </p>
          <p className="sr-only">npkill median {npkillMs.toFixed(2)} ms</p>
        </div>
        <div className="flex flex-col gap-2.5">
          <div aria-hidden="true" className="relative h-7 overflow-hidden bg-site-cobalt">
            <span
              className="absolute inset-0 border-l-[0.25rem] border-white bg-site-cobalt bg-clip-padding motion-safe:transition-transform duration-300 ease-out"
              style={{
                // The separator sits at the same share of the drawable width
                // (total width minus the original 0.25rem gap).
                transform: `translateX(calc(${(100 * slayMs) / (slayMs + npkillMs)}% - ${(0.25 * slayMs) / (slayMs + npkillMs)}rem))`,
                backgroundSize: "3px 3px",
                backgroundImage: "radial-gradient(white 1px,transparent 1px)",
              }}
            />
          </div>
          <div aria-hidden="true" className="flex gap-1 text-[14px]/[19px] text-site-ink-2">
            {[slayMs, npkillMs].map((cost, i) => (
              <span key={i} className="min-w-0 flex-1">
                {i ? "npkill" : "SLAY"}{" "}
                <b className="ml-1 font-semibold text-site-ink tabular-nums">
                  {cost.toFixed(2)} ms
                </b>
              </span>
            ))}
          </div>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-4">
          <p className="max-w-[26rem] text-site-ink-2">
            Paired Linux full-stat warm scans of 64 disposable projects, including process startup. Builds and runners are reported separately; linked reports include first-touch and deeper workloads. Native executable timings; the npm launcher adds Node startup and digest verification. Not a universal or cold-device claim.
          </p>
          <Link
            href={run.report}
            className="group inline-flex min-h-11 items-center gap-2.5 border border-transparent bg-site-cobalt pr-3.5 pl-[18px] font-medium text-white hover:bg-site-cobalt-press"
          >
            See measured results
            <ArrowRight
              size={30}
              strokeWidth={1.35}
              className="motion-safe:transition-transform duration-200 motion-safe:group-hover:translate-x-[3px]"
            />
          </Link>
        </div>
      </div>
    </div>
  );
}

const regions = [
  ["Linux", "x86-64", "Guarded cleanup", Terminal],
  ["macOS", "arm64", "Local cleanup", Apple],
  ["Windows", "x86-64", "Local NTFS cleanup", Grid2X2],
] as const;
export function Regions() {
  return (
    <div className="@container flex w-full min-w-0 flex-col gap-[22px] min-[1100px]:gap-[26px]">
      <div className="grid w-[min(480px,100%)] grid-cols-3 items-center gap-2 py-5 @max-[calc(288px+1rem)]:hidden" aria-hidden>
        {regions.map(([name,,,Icon])=><div key={name} className="flex min-h-[80px] items-center justify-center rounded-[9px] bg-site-pale text-site-cobalt"><Icon size={32} strokeWidth={1.3}/></div>)}
      </div>
      <div className="border-t border-site-rule pt-3 min-[1100px]:-mt-2">
        <ul id="platforms" aria-label="Source preview platform support" tabIndex={-1} className="grid w-[min(480px,100%)] grid-cols-[repeat(auto-fit,minmax(min(96px,100%),1fr))] gap-x-2 gap-y-3 min-[1100px]:flex min-[1100px]:w-full min-[1100px]:justify-between">
          {regions.map(([name, code, support, Icon]) => (
            <li className="min-w-0 min-[1100px]:w-[100px]" key={name}>
              <div className="mb-2 flex min-h-[80px] items-center justify-center rounded-[9px] bg-site-pale text-site-cobalt @min-[calc(288px+1rem)]:hidden" aria-hidden="true"><Icon size={32} strokeWidth={1.3}/></div>
              <div className="flex flex-col gap-[3px] text-[13px]/[18px] text-site-ink-2">
                <span className="font-semibold text-site-ink">{name}</span>
                {code}
                <code className="font-site-mono tracking-normal text-site-ink">{support}</code>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export function Reveal({
  children,
  className,
}: {
  children: React.ReactNode;
  className: string;
}) {
  const grid = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const container = grid.current;
    if (!container || typeof IntersectionObserver !== "function") return;
    function show(card: Element) {
      card.setAttribute("data-shown", "");
      observer.unobserve(card);
    }
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) show(e.target);
      });
    });
    function showFocused() {
      if (!container) return;
      for (const child of container.children) {
        if (child.contains(document.activeElement)) show(child);
      }
    }
    for (const child of container.children) observer.observe(child);
    // Focused destinations bypass the decorative reveal and stay shown after blur.
    container.addEventListener("focusin", showFocused);
    showFocused();
    // Start from readable static content. Hide off-screen cards only after
    // hydration has successfully attached the reveal observer.
    container.setAttribute("data-reveal-ready", "");
    return () => {
      observer.disconnect();
      container.removeEventListener("focusin", showFocused);
      container.removeAttribute("data-reveal-ready");
    };
  }, []);
  return (
    <div ref={grid} className={className}>
      {children}
    </div>
  );
}

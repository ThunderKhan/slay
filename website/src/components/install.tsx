"use client";
import { useState, useRef, useEffect, useSyncExternalStore } from "react";
import {
  Apple,
  Check,
  Copy as CopyIcon,
  Terminal,
  Grid2X2,
  X,
} from "lucide-react";
const systems = ["macOS", "Linux", "Windows"];
function detected() {
  return /Windows/i.test(navigator.userAgent)
    ? 2
    : /Linux/i.test(navigator.userAgent) &&
        !/Android/i.test(navigator.userAgent)
      ? 1
      : 0;
}
let selected: number | undefined;
function system() {
  return (
    selected ??
    (document.cookie.includes("slay_install_platform=windows") ? 2 : document.cookie.includes("slay_install_platform=linux") ? 1 : document.cookie.includes("slay_install_platform=macos") ? 0 : detected())
  );
}
function subscribe(fn: () => void) {
  window.addEventListener("install-change", fn);
  return () => window.removeEventListener("install-change", fn);
}
function choose(i: number) {
  selected = i;
  document.cookie =
    "slay_install_platform=" +
    (["macos","linux","windows"][i]) +
    "; Path=/; Max-Age=31536000; SameSite=Lax";
  window.dispatchEvent(new Event("install-change"));
}
const server = () => 1;
export function Copy({
  value,
  className = "",
  full = false,
  command = false,
  onFailureChange,
}: {
  value: string;
  className?: string;
  full?: boolean;
  command?: boolean;
  onFailureChange?: (command: string | null) => void;
}) {
  const [feedback, setFeedback] = useState<{ value: string; failed: boolean } | null>(null);
  const timer = useRef(0), attempt = useRef(0);
  const current = feedback?.value === value ? feedback : null;
  const copied = current?.failed === false, failed = current?.failed === true;
  useEffect(() => () => {
    attempt.current++;
    clearTimeout(timer.current);
  }, []);
  async function copy() {
    const request = ++attempt.current;
    clearTimeout(timer.current);
    setFeedback(null);
    onFailureChange?.(null);
    try {
      await navigator.clipboard.writeText(value);
    } catch {
      if (request !== attempt.current) return;
      setFeedback({ value, failed: true });
      onFailureChange?.(value);
      return;
    }
    if (request !== attempt.current) return;
    setFeedback({ value, failed: false });
    timer.current = window.setTimeout(() => {
      if (request === attempt.current) setFeedback(null);
    }, 1800);
  }
  const icon = copied ? (
    <Check size={full ? 16 : 14} />
  ) : failed ? (
    <X size={full ? 16 : 14} />
  ) : (
    <CopyIcon size={full ? 16 : 14} strokeWidth={2.2} />
  );
  return (
    <button
      onClick={copy}
      aria-label={full ? "Copy build commands" : "Copy " + value}
      className={className}
      data-copied={copied || undefined}
      data-copy-failed={failed || undefined}
      title={failed ? "Couldn't copy. Try again or copy the text manually." : undefined}
    >
      {full ? (
        <>
          {icon}
          <span className="grid max-[520px]:sr-only">
            <span className="[grid-area:1/1]">
              {copied ? "Copied" : failed ? "Failed" : "Copy"}
            </span>
            <span className="invisible [grid-area:1/1]">Copied</span>
          </span>
        </>
      ) : command ? (
        <>
          <span className="text-site-dim">$</span>
          {value}
          {icon}
        </>
      ) : copied ? (
        "Copied"
      ) : failed ? (
        "Copy failed"
      ) : (
        value
      )}
      <span className="sr-only" aria-live="polite">
        {copied ? "Copied" : failed && !full ? "Couldn't copy. Try again or copy the text manually." : ""}
      </span>
    </button>
  );
}
function InstallerCommandPanel({ cmd, index, large }: { cmd: string; index: number; large: boolean }) {
  const [copyFailure, setCopyFailure] = useState<string | null>(null);
  return (
    <>
      <div
        role="tabpanel"
        className={
          "flex items-center justify-between gap-3 bg-site-graphite-2 py-2 pr-2 " +
          (large
            ? "mx-2 mt-2 min-h-[60px] rounded-[26px] pl-[clamp(16px,3vw,22px)]"
            : "min-h-[62px] rounded-[13px] pl-[clamp(14px,3vw,20px)]")
        }
      >
        <div className="flex min-w-0 items-baseline gap-[clamp(10px,2vw,14px)] font-site-mono text-[length:clamp(12.5px,0.6rem+0.9vw,17px)]/[1.55] tracking-normal">
          <span className="text-site-grey select-none">{index === 2 ? ">" : "$"}</span>
          <code className="[font:inherit] wrap-anywhere whitespace-pre-wrap">
            {cmd}
          </code>
        </div>
        <Copy
          value={cmd}
          onFailureChange={setCopyFailure}
          full
          className={
            "inline-flex flex-none items-center gap-2 bg-site-cobalt text-white hover:bg-site-cobalt-press max-[520px]:justify-center max-[520px]:p-0 max-[520px]:h-11 motion-safe:data-copied:animate-[copied_300ms_ease-out] " +
            (large
              ? "h-10 rounded-[16px] pr-4 pl-3.5 text-[14px]/none font-medium max-[520px]:w-11"
              : "h-[42px] rounded-[10px] pr-[18px] pl-[15px] text-[15px]/none font-semibold max-[520px]:w-11")
          }
        />
      </div>
      <p role="status" className={copyFailure === cmd ? "px-3 pt-2 text-[13px] text-site-cream" : "sr-only"}>
        {copyFailure === cmd ? "Couldn't copy. Select the build commands and copy them manually, or try Copy again." : ""}
      </p>
    </>
  );
}
export function Install({ large = false }) {
  const index = useSyncExternalStore(subscribe, system, server),
    os = useSyncExternalStore(subscribe, detected, server);
  // Pin the observed, verified integration revision; no release archive yet.
  const cmd = [
    "git clone --branch edith/slay-integration https://github.com/ThunderKhan/slay.git",
    "cd slay",
    "git checkout --detach f31fe510510005433c55981ce224745cbd90d8db",
    "blood pkg fetch",
    "git diff --exit-code -- package.lock",
    index === 2 ? "blood build --frozen --release -o slay.exe" : "blood build --frozen --release -o ./slay",
    index === 2 ? ".\\slay.exe --version" : "./slay --version",
  ].join("\n");
  const order = [os, ...[0, 1, 2].filter((i) => i !== os)];
  return (
    <div
      className={
        "flex w-full flex-col bg-site-graphite text-left text-white " +
        (large
          ? "overflow-clip rounded-[26px] pt-2"
          : "gap-1.5 rounded-[18px] p-1.5")
      }
    >
      <div
        role="tablist"
        aria-label="Operating system"
        className={
          "flex min-h-10 flex-wrap items-center gap-x-0.5 gap-y-[12px] " +
          (large ? "border-b border-site-rule-dark px-2 pb-2" : "pl-0.5")
        }
      >
        {order.map((i, j) => {
          const Icon = [Apple, Terminal, Grid2X2][i];
          return (
            <button
              key={i}
              role="tab"
              aria-selected={index === i}
              tabIndex={index === i ? 0 : -1}
              className={
                "relative inline-flex items-center gap-2 text-[14px]/[19px] font-medium text-site-grey hover:text-white before:absolute before:inset-x-0 before:-inset-y-[5px] before:content-[''] max-[420px]:gap-1.5 aria-selected:bg-site-graphite-3 aria-selected:text-white max-[360px]:min-w-max max-[360px]:flex-1 max-[360px]:justify-center max-[360px]:gap-1 max-[360px]:px-1 max-[360px]:text-xs " +
                (large
                  ? "h-9 rounded-[18px] px-3.5"
                  : "h-[34px] rounded-[8px] px-3 max-[420px]:px-[9px]")
              }
              onClick={() => choose(i)}
              onKeyDown={(e) => {
                const next = (
                  {
                    ArrowRight: (j + 1) % 3,
                    ArrowLeft: (j + 2) % 3,
                    Home: 0,
                    End: 2,
                  } as Record<string, number>
                )[e.key];
                if (next !== undefined) {
                  e.preventDefault();
                  choose(order[next]);
                  e.currentTarget.parentElement
                    ?.querySelectorAll("button")
                    [next].focus();
                }
              }}
            >
              <Icon size={16} fill={i === 1 ? "none" : "currentColor"} />
              {systems[i]}
            </button>
          );
        })}
      </div>
      <InstallerCommandPanel key={cmd} cmd={cmd} index={index} large={large} />
      <p className="px-3 py-2 text-[13px] text-site-grey">
        Source preview · Requires <a className="text-white underline" href="https://github.com/anomalyco/blood/releases/tag/v0.0.26">Blood 0.0.26</a> and Clang 16+. {index === 1 ? "Linux: guarded cleanup." : systems[index] + ": discovery only; removal disabled."} No published binary yet.
      </p>
      {large && (
        <div className="@container pt-4 pr-[30px] pb-11 pl-[31px]">
          <pre className="font-site-mono text-[length:min(15px,3.26cqw)] leading-[1.25] tracking-normal text-site-grey whitespace-pre-wrap">
            <span className="text-white">{`# Once the verified executable is on PATH
$ slay --version
v0.1.0

$ slay --dry-run
`}</span>
            {`# Review candidates in the native terminal.
# No removal is performed in a dry run.
# Press q to exit.`}
          </pre>
        </div>
      )}
    </div>
  );
}
export function Closing() {
  return (
    <section className="relative overflow-clip bg-site-cobalt pt-[clamp(72px,3rem+5vw,112px)] pb-[clamp(64px,3rem+3.34vw,96px)] text-white">
      <div aria-hidden className="wings closing" />
      <div className="site-wrap flex flex-col items-center text-center">
        <h2 className="text-site-close text-balance">
          Ready to reclaim your disk?
        </h2>
        <p className="mt-[22px] max-w-[780px] text-[length:var(--text-site-lede)]/[28px] text-balance text-site-pale-2">
          Build SLAY from source and start with a dry run on a disposable project. The verified binary is standalone once compiled.
        </p>
        <div className="mt-[clamp(36px,2rem+2vw,56px)] w-[min(900px,100%)]">
          <Install large />
        </div>
      </div>
    </section>
  );
}

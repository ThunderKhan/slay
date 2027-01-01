"use client";
import { useState, useRef, useEffect, useSyncExternalStore, useId } from "react";
import { Wings } from "./wings";
import {
  Apple,
  Check,
  Copy as CopyIcon,
  Terminal,
  Grid2X2,
  ChevronDown,
  X,
} from "lucide-react";
const systems = ["macOS", "Linux", "Windows"];
const compilerMegabytes = [140, 144, 128];
const previewPlatforms = ["macOS arm64 (zsh or Bash)", "Linux x86-64 (Bash or zsh)", "Windows x86-64 (PowerShell 5.1+)"];
// Exact native-tested compact launcher commands from e11d7ff4e1547a4ffd420acd47073a9a4308ab8a.
// The reviewed public Git prefix is resolved to that full commit in native CI.
// Launchers authenticate the pinned Python bootstrap; runtime remains 720ff8f.
const POSIX_INSTALL = ". <(s=$(curl -fsSL --max-redirs 0 -m60 https://raw.githubusercontent.com/ThunderKhan/slay/e11d7ff4e1547a4f/i.sh)&&[ -n \"$s\" ]&&printf '%s\\n' \"$s\"||echo 'return 1')";
const WINDOWS_INSTALL = "&{$s=irm https://raw.githubusercontent.com/ThunderKhan/slay/e11d7ff4e1547a4f/i.ps1 -EA Stop -MaximumRedirection 0;if(!$s){throw 'Empty'};&([scriptblock]::Create($s))}";
const launcherSource = "https://github.com/ThunderKhan/slay/blob/e11d7ff4e1547a4ffd420acd47073a9a4308ab8a/";
export const installGuide = launcherSource + "docs/PREVIEW_INSTALL.md";
function detected() {
  return /Windows/i.test(navigator.userAgent)
    ? 2
    : /Linux/i.test(navigator.userAgent) &&
        !/Android/i.test(navigator.userAgent)
      ? 1
      : 0;
}
const platformCookie = "slay_install_platform";
const platformValues = ["macos", "linux", "windows"] as const;
let selected: number | undefined;
function system() {
  if (selected !== undefined) return selected;
  try {
    const stored = document.cookie.split(";")
      .map((entry) => entry.trim())
      .find((entry) => entry.startsWith(`${platformCookie}=`));
    const index = platformValues.findIndex((value) => stored === `${platformCookie}=${value}`);
    if (index >= 0) return index;
  } catch (error) {
    // An embedded/blocked cookie context can still use the detected OS.
    if (!(error instanceof DOMException) || error.name !== "SecurityError") throw error;
  }
  return detected();
}
function subscribe(fn: () => void) {
  window.addEventListener("install-change", fn);
  return () => window.removeEventListener("install-change", fn);
}
function choose(i: number) {
  selected = i;
  try {
    document.cookie = `${platformCookie}=${platformValues[i]}; Path=/; Max-Age=31536000; SameSite=Lax`;
  } catch (error) {
    // Keep the explicit in-memory choice if persistence is blocked.
    if (!(error instanceof DOMException) || error.name !== "SecurityError") throw error;
  }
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
    <>
      <button
        onClick={copy}
        aria-label={full ? "Copy install command" : "Copy " + value}
        className={className}
        data-copied={copied || undefined}
        data-copy-failed={failed || undefined}
        title={failed && !command ? "Couldn't copy. Try again or copy the text manually." : undefined}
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
            <span translate="no">{value}</span>
            {icon}
          </>
        ) : copied ? (
          "Copied"
        ) : failed ? (
          "Copy failed"
        ) : (
          value
        )}
        {!command && (
          <span className="sr-only" aria-live="polite">
            {copied ? "Copied" : failed && !full ? "Couldn't copy. Try again or copy the text manually." : ""}
          </span>
        )}
      </button>
      {command && (
        <div className={failed ? "w-full min-w-0 flex-none space-y-1 font-site text-[0.8125rem]/[1.4] tracking-normal" : "sr-only"}>
          <p role="status">
            {copied ? "Copied" : failed ? "Couldn't copy. Try again, or copy the selectable command below." : ""}
          </p>
          {failed && (
            <input
              aria-label="Command to copy manually"
              translate="no"
              type="text"
              readOnly
              value={value}
              spellCheck={false}
              onFocus={(event) => event.currentTarget.select()}
              onClick={(event) => event.currentTarget.select()}
              className="block w-full min-w-0 rounded-[7px] border border-current bg-transparent px-2 py-1 font-site-mono text-base tracking-normal"
            />
          )}
        </div>
      )}
    </>
  );
}
function InstallerCommandPanel({ cmd, index, large }: { cmd: string; index: number; large: boolean }) {
  const [copyFailure, setCopyFailure] = useState<string | null>(null);
  const [fullCommand, setFullCommand] = useState(false);
  const commandId = useId();
  return (
    <>
      <div className="flex items-center justify-end px-3">
        <button
          type="button"
          aria-expanded={fullCommand}
          aria-controls={commandId}
          onClick={() => setFullCommand(!fullCommand)}
          className="inline-flex min-h-10 items-center gap-1.5 text-[13px] font-medium text-site-grey hover:text-white max-sm:min-h-11"
        >
          {fullCommand ? "Collapse command" : "View full command"}
          <ChevronDown size={14} className={fullCommand ? "rotate-180" : ""} aria-hidden />
        </button>
      </div>
      <div
        className={
          "flex justify-between gap-3 bg-site-graphite-2 py-2 pr-2 " +
          (fullCommand ? "items-start " : "items-center ") +
          (large
            ? "mx-2 mt-2 min-h-[60px] rounded-[26px] pl-[clamp(16px,3vw,22px)]"
            : "min-h-[62px] rounded-[13px] pl-[clamp(14px,3vw,20px)]")
        }
      >
        <div className="flex min-w-0 flex-1 items-baseline gap-[clamp(10px,2vw,14px)] font-site-mono text-[length:clamp(12.5px,0.6rem+0.9vw,17px)]/[1.55] tracking-normal">
          <span className="text-site-grey select-none" aria-hidden>{index === 2 ? ">" : "$"}</span>
          <pre
            translate="no"
            id={commandId}
            tabIndex={0}
            role="region"
            aria-label={`${large ? "Closing" : "Top"} preview ${fullCommand ? "full install command" : "install command, scroll to inspect"}`}
            className={
              "min-w-0 flex-1 overflow-x-auto [font:inherit] [scrollbar-width:thin] " +
              (fullCommand ? "wrap-anywhere whitespace-pre-wrap" : "whitespace-pre")
            }
          ><code className="[font:inherit]">{cmd}</code></pre>
        </div>
        <Copy
          value={cmd}
          onFailureChange={setCopyFailure}
          full
          className={
            "inline-flex flex-none items-center gap-2 bg-site-cobalt text-white hover:bg-site-cobalt-press active:bg-site-cobalt-press max-[520px]:justify-center max-[520px]:p-0 max-[520px]:h-11 motion-safe:data-copied:animate-[copied_300ms_ease-out] " +
            (large
              ? "h-10 rounded-[16px] pr-4 pl-3.5 text-[14px]/none font-medium max-[520px]:w-11"
              : "h-[42px] rounded-[10px] pr-[18px] pl-[15px] text-[15px]/none font-semibold max-[520px]:w-11")
          }
        />
      </div>
      {/* A delayed clipboard failure must not move the command or its retry target. */}
      <p role="status" className={copyFailure === cmd ? "px-3 pb-2 text-[13px] text-site-cream" : "sr-only"}>
        {copyFailure === cmd
          ? fullCommand
            ? "Couldn't copy. Select and copy the command above, or try Copy again."
            : "Couldn't copy. Choose View full command and copy the text, or try Copy again."
          : ""}
      </p>
    </>
  );
}
export function Install({ large = false }) {
  const index = useSyncExternalStore(subscribe, system, server),
    os = useSyncExternalStore(subscribe, detected, server);
  const tabsId = useId();
  const cmd = index === 2 ? WINDOWS_INSTALL : POSIX_INSTALL;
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
              id={`${tabsId}-tab-${i}`}
              aria-controls={`${tabsId}-panel`}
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
      <div
        role="tabpanel"
        id={`${tabsId}-panel`}
        aria-labelledby={`${tabsId}-tab-${index}`}
        className={"flex min-w-0 flex-col " + (large ? "" : "gap-1.5")}
      >
        <InstallerCommandPanel key={systems[index]} cmd={cmd} index={index} large={large} />
        <p className="px-3 py-2 text-[13px] text-site-grey">
          Source preview 720ff8f · {previewPlatforms[index]}. Requires Git, Python 3.12+, {index === 2 ? "curl.exe" : "curl"} and Clang 16+{index !== 2 ? ", plus unzip and sha256sum or shasum" : ""}. Downloads about {compilerMegabytes[index]} MB (Blood compiler). Builds locally; enables <code translate="no" className="font-site-mono">slay</code> in this shell unless the name is taken. {index === 1 ? "Linux: guarded cleanup." : systems[index] + ": discovery only; removal disabled."} No published binary yet. <a className="text-white underline" href={launcherSource + (index === 2 ? "i.ps1" : "i.sh")}>Review pinned launcher</a> (GitHub HTTPS trust; bootstrap and compiler checksummed). <a className="text-white underline" href={installGuide}>Install, removal and checksum guide</a>.
        </p>
        {large && (
          <div className="@container pt-4 pr-[30px] pb-11 pl-[31px]">
            <pre className="font-site-mono text-[length:clamp(0.8125rem,3.26cqw,0.9375rem)] leading-[1.25] tracking-normal text-site-grey whitespace-pre-wrap wrap-anywhere">
              <span className="text-white">{`# After install, if slay is on this shell's PATH\n`}</span><span translate="no" className="text-white">{`${index === 2 ? ">" : "$"} slay --version
v0.1.0

${index === 2 ? ">" : "$"} slay --dry-run
`}</span>
              {`# Review candidates in the native terminal.
# No removal is performed in a dry run.
# Press q to exit.`}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}
export function Closing() {
  return (
    <section className="relative overflow-clip bg-site-cobalt pt-[clamp(72px,3rem+5vw,112px)] pb-[clamp(64px,3rem+3.34vw,96px)] text-white">
      <Wings closing />
      <div className="site-wrap flex flex-col items-center text-center">
        <h2 className="text-site-close text-balance">
          Install the SLAY preview.
        </h2>
        <p className="mt-[22px] max-w-[780px] text-[length:var(--text-site-lede)]/[max(28px,1.47em)] text-balance text-site-pale-2">
          Install the source preview with one paste, then start with a dry run on a disposable project. The installed executable is standalone.
        </p>
        <div className="mt-[clamp(36px,2rem+2vw,56px)] w-[min(900px,100%)]">
          <Install large />
        </div>
      </div>
    </section>
  );
}

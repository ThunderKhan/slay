"use client";
import { useState, useRef, useEffect } from "react";
import { Wings } from "./wings";
import {
  Check,
  Copy as CopyIcon,
  X,
} from "lucide-react";
// The same source-preview launcher is used on each supported desktop OS.
const INSTALL_COMMAND = "npx ThunderKhan/slay install";
export const installGuide = "https://github.com/ThunderKhan/slay/blob/main/npm-slay/README.md";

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
export function Install({ large = false }) {
  const [copyFailure, setCopyFailure] = useState<string | null>(null);
  return (
    <div
      role="group"
      aria-label={large ? "Closing installer" : "Top installer"}
      className={
        "flex w-full flex-col bg-site-graphite text-left text-white " +
        (large ? "overflow-clip rounded-[26px] p-2" : "gap-1.5 rounded-[18px] p-1.5")
      }
    >
      <div
        className={
          "flex items-center justify-between gap-3 bg-site-graphite-2 py-2 pr-2 " +
          (large
            ? "min-h-[60px] rounded-[20px] pl-[clamp(16px,3vw,22px)]"
            : "min-h-[62px] rounded-[13px] pl-[clamp(14px,3vw,20px)]")
        }
      >
        <div className="flex min-w-0 flex-1 items-baseline gap-[clamp(10px,2vw,14px)] font-site-mono text-[length:clamp(12.5px,0.6rem+0.9vw,17px)]/[1.55] tracking-normal">
          <span className="text-site-grey select-none" aria-hidden>$</span>
          <pre
            translate="no"
            tabIndex={0}
            role="region"
            aria-label={large ? "Closing install command" : "Top install command"}
            className="min-w-0 flex-1 [font:inherit] whitespace-pre-wrap wrap-anywhere"
          ><code className="[font:inherit]">{INSTALL_COMMAND}</code></pre>
        </div>
        <Copy
          value={INSTALL_COMMAND}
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
      <p role="status" className={copyFailure === INSTALL_COMMAND ? "px-3 pb-2 text-[13px] text-site-cream" : "sr-only"}>
        {copyFailure === INSTALL_COMMAND
          ? "Couldn't copy. Select and copy the command above, or try Copy again."
          : ""}
      </p>
    </div>
  );
}
export function Closing() {
  return (
    <section className="relative overflow-clip bg-site-cobalt pt-[clamp(72px,3rem+5vw,112px)] pb-[clamp(64px,3rem+3.34vw,96px)] text-white">
      <Wings closing />
      <div className="site-wrap flex flex-col items-center text-center">
        <h2 className="text-site-close text-balance">
          Install SLAY.
        </h2>
        <p className="mt-[22px] max-w-[780px] text-[length:var(--text-site-lede)]/[max(28px,1.47em)] text-balance text-site-pale-2">
          Install from GitHub, then try slay --dry-run to review folders before removing anything.
        </p>
        <div className="mt-[clamp(36px,2rem+2vw,56px)] w-[min(900px,100%)]">
          <Install large />
        </div>
      </div>
    </section>
  );
}

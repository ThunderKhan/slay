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
const previewPlatforms = ["macOS arm64", "Linux x86-64", "Windows x86-64 (PowerShell 5.1+)"];
// Literal paste strings from the native CI command generator at wrapper
// 89542cf5135508de3d549ef7f9f05c87b7416a5e. The wrapper builds pinned 720ff8f
// locally; no Slay release binary exists. Keep these exact, including quoting.
const POSIX_INSTALL = "slay_dir=$(p=$(mktemp) && trap 'rm -f \"$p\"' EXIT && curl --fail --silent --show-error --location --proto \"=https\" --proto-redir \"=https\" --max-time 60 --max-filesize 1048576 \"https://raw.githubusercontent.com/ThunderKhan/slay/89542cf5135508de3d549ef7f9f05c87b7416a5e/tools/preview_install.py\" -o \"$p\" && python3 -I -c 'import hashlib,sys;sys.exit(0 if hashlib.sha256(open(sys.argv[1],\"rb\").read()).hexdigest()==sys.argv[2] else \"Bootstrap checksum mismatch\")' \"$p\" \"4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5\" && python3 -I \"$p\" install) && if command -v slay >/dev/null 2>&1; then printf \"Installed at %s; existing slay left unchanged.\\n\" \"$slay_dir\"; else old_path=${PATH-}; export PATH=\"${PATH:+$PATH:}$slay_dir\"; if [ \"$(command -v slay)\" = \"$slay_dir/slay\" ]; then slay --version; else export PATH=\"$old_path\"; printf \"Could not resolve installed slay; PATH unchanged.\\n\" >&2; false; fi; fi";
const WINDOWS_INSTALL = "& { $p=Join-Path ([IO.Path]::GetTempPath()) ('slay-bootstrap-'+[Guid]::NewGuid()+'.py'); [IO.File]::Open($p,[IO.FileMode]::CreateNew).Dispose(); try { curl.exe --fail --silent --show-error --location --proto \"=https\" --proto-redir \"=https\" --max-time 60 --max-filesize 1048576 \"https://raw.githubusercontent.com/ThunderKhan/slay/89542cf5135508de3d549ef7f9f05c87b7416a5e/tools/preview_install.py\" -o $p; if ($LASTEXITCODE -ne 0 -or (Get-FileHash -LiteralPath $p -Algorithm SHA256 -ErrorAction Stop).Hash -ine '4919378788398ebdca8067fd2e09434b05aad93ffe4dc1b0d7dd8013730be5f5') {throw 'Bootstrap checksum/download mismatch'}; $encoded=& python -I $p install --base64; if ($LASTEXITCODE -ne 0 -or -not $encoded) {throw 'SLAY preview installation failed'}; $dir=[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String([string]$encoded)); if (Get-Command slay -ErrorAction SilentlyContinue) { Write-Output ('Installed at '+$dir+'; existing slay left unchanged.') } else { $oldPath=$env:Path; $env:Path=if ($env:Path) {$env:Path+';'+$dir} else {$dir}; $resolved=Get-Command slay -CommandType Application -ErrorAction SilentlyContinue; if (-not $resolved -or $resolved.Source -ine (Join-Path $dir 'slay.exe')) { $env:Path=$oldPath; throw 'Could not resolve installed slay; PATH unchanged' }; slay --version; if ($LASTEXITCODE -ne 0) {throw 'Installed slay version check failed'} } } finally { Remove-Item -LiteralPath $p -ErrorAction Stop } }";
const installGuide = "https://github.com/ThunderKhan/slay/blob/89542cf5135508de3d549ef7f9f05c87b7416a5e/docs/PREVIEW_INSTALL.md";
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
function InstallerCommandPanel({ cmd, index, large, tabsId }: { cmd: string; index: number; large: boolean; tabsId: string }) {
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
      <p role="status" className={copyFailure === cmd ? "px-3 pb-2 text-[13px] text-site-cream" : "sr-only"}>
        {copyFailure === cmd ? "Couldn't copy. View the full command and select it to copy manually, or try Copy again." : ""}
      </p>
      <div
        role="tabpanel"
        id={`${tabsId}-panel`}
        aria-labelledby={`${tabsId}-tab-${index}`}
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
            aria-label={fullCommand ? "Full install command" : "Install command, scroll to inspect"}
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
      <InstallerCommandPanel key={systems[index]} cmd={cmd} index={index} large={large} tabsId={tabsId} />
      <p className="px-3 py-2 text-[13px] text-site-grey">
        Source preview · {previewPlatforms[index]}. Requires Git, Python 3.12+, {index === 2 ? "curl.exe" : "curl"} and Clang 16+{index !== 2 ? ", plus unzip and sha256sum or shasum" : ""}. Downloads about {compilerMegabytes[index]} MB (Blood compiler). Builds and installs locally; enables <code translate="no" className="font-site-mono">slay</code> in this shell unless the name is taken. {index === 1 ? "Linux: guarded cleanup." : systems[index] + ": discovery only; removal disabled."} No published binary yet. <a className="text-white underline" href={installGuide}>Install and removal guide</a>.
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
  );
}
export function Closing() {
  return (
    <section className="relative overflow-clip bg-site-cobalt pt-[clamp(72px,3rem+5vw,112px)] pb-[clamp(64px,3rem+3.34vw,96px)] text-white">
      <Wings closing />
      <div className="site-wrap flex flex-col items-center text-center">
        <h2 className="text-site-close text-balance">
          Ready to reclaim your disk?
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

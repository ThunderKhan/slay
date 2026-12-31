import Image from "next/image";
export function DashboardDemo() {
  return (
    <div
      role="region"
      aria-label="Native dry-run capture"
      className="site-squircle-frame relative flex flex-col overflow-clip rounded-[12px] border border-site-line-dark bg-site-graphite font-[family-name:var(--font-app),ui-sans-serif,system-ui,sans-serif] tracking-normal text-white"
    >
      <div className="grid min-h-[38px] flex-none grid-cols-[45px_minmax(0,1fr)] items-center gap-[12px] bg-site-graphite-2 px-[14px] py-[4px] min-[640px]:grid-cols-[45px_minmax(0,1fr)_45px]">
        <span className="flex flex-none gap-[6px]" aria-hidden="true">
          {[0, 1, 2].map((n) => (
            <i key={n} className="size-[11px] rounded-full bg-site-mark-dark" />
          ))}
        </span>
        <span className="min-w-0 max-w-full justify-self-center rounded-[6px] bg-site-graphite px-[clamp(16px,4vw,60px)] py-[4px] text-center text-[0.75rem]/[1.416667] text-site-grey wrap-anywhere max-[639px]:px-[8px]">
          SLAY — dry run on disposable projects
        </span>
      </div>
      <Image src="/assets/terminal.svg" alt="Native SLAY dry-run terminal with katana and keyboard controls. Scan complete: five matches, 9 MB measured. .next in web/site selected for review; review before removal." width={1368} height={674} unoptimized className="h-auto w-full"/>
      <div className="flex justify-end border-t border-site-line-dark bg-site-graphite-2 px-3 py-1">
        <a
          href="/assets/terminal.svg"
          className="site-proof-link inline-flex min-h-11 min-w-0 items-center rounded-[6px] px-2 text-[0.8125rem]/[1.4] text-site-grey underline underline-offset-2 wrap-anywhere hover:text-white"
        >
          View full-size terminal capture
        </a>
      </div>
    </div>
  );
}

import Image from "next/image";
export function DashboardDemo() {
  return (
    <div
      role="region"
      aria-label="Native dry-run capture"
      className="relative flex flex-col overflow-clip rounded-[12px] border border-site-line-dark bg-site-graphite font-[family-name:var(--font-app),ui-sans-serif,system-ui,sans-serif] tracking-normal text-white"
    >
      <div className="flex h-[38px] flex-none items-center gap-3 bg-site-graphite-2 px-3.5">
        <span className="flex flex-none gap-1.5">
          {[0, 1, 2].map((n) => (
            <i key={n} className="size-[11px] rounded-full bg-site-mark-dark" />
          ))}
        </span>
        <span className="mx-auto max-w-[min(70%,460px)] -translate-x-6 truncate rounded-[6px] bg-site-graphite px-[clamp(16px,4vw,60px)] py-1 text-[12px]/[17px] text-site-grey">
          SLAY — dry run on disposable projects
        </span>
      </div>
      <Image src="/assets/terminal.svg" alt="Verified native SLAY dry-run terminal, displaying the katana, scan results, selected project and keyboard hints" width={1368} height={674} unoptimized className="h-auto w-full"/>
    </div>
  );
}

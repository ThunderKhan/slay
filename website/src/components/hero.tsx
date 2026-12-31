import { Install } from "./install";
import { Wings } from "./wings";
import Link from "next/link";
import { tools, Mark } from "./marks";
function Skyline() {
  // Interpolate a stepped ridge, then add a row of detached square tips.
  const profile = [
    [0, 6],
    [14, 6],
    [23, 7],
    [30, 4],
    [36, 4],
    [40, 6],
    [43, 13],
    [47, 18],
    [50, 18],
    [54, 13],
    [63, 12],
    [70, 10],
    [82, 10],
    [89, 8],
    [96, 10],
    [105, 10],
    [112, 7],
    [118, 7],
    [124, 10],
    [132, 18],
    [137, 18],
    [143, 13],
    [149, 9],
    [156, 8],
    [159, 10],
    [166, 9],
    [179, 7],
  ];
  const ridge = Array.from({ length: 180 }, (_, x) => {
    const end = Math.max(
      1,
      profile.findIndex(([start]) => start >= x),
    );
    const [x0, y0] = profile[end - 1],
      [x1, y1] = profile[end];
    return Math.round(y0 + ((x - x0) * (y1 - y0)) / (x1 - x0));
  });
  return (
    <svg
      aria-hidden
      viewBox="0 0 1440 144"
      preserveAspectRatio="xMidYMax slice"
      className="mt-[clamp(40px,4.9vw,70px)] h-[max(96px,10vw)] w-full"
    >
      {/* All columns share the same paint; a single deterministic compound path
          keeps the imported ridge geometry without 180 SVG elements. */}
      <path
        fill="currentColor"
        d={ridge.map((height, x) => `M${x * 8} ${144 - 8 * height}h6v6h-6ZM${x * 8} ${152 - 8 * height}h8.1V144h-8.1Z`).join("")}
      />
    </svg>
  );
}
export function Hero() {
  return (
    <section className="relative flex flex-col bg-white pt-[clamp(56px,2rem+6.95vw,132px)]">
      <Wings />
      <div className="site-wrap flex flex-col items-center text-center">
        <h1 className="text-site-hero text-balance">
          <span className="inline-block">Find what takes up space.</span>{" "}
          <span className="inline-block">Keep what matters.</span>
        </h1>
        <p className="mt-[23px] max-w-[44rem] text-(length:--text-site-lede) leading-[max(28px,1.47em)] text-balance text-site-ink-2">
          Find forgotten dependencies, caches and build outputs with a native terminal. Review the folders and their last activity, then decide what to keep.
        </p>
        <div id="install" className="mt-[39px] w-[min(740px,100%)]">
          <Install />
        </div>
        <p className="mt-[30px] flex flex-wrap items-center justify-center gap-x-[10px] gap-y-[6px] text-[14px]/[19px] text-site-ink-2">
          <Link href="https://github.com/ThunderKhan/slay/blob/main/LICENSE" className="hover:underline">MIT open source</Link>
          <span className="text-site-dim">·</span>
          <span>Built in Blood · Development preview</span>
        </p>
        <div className="mt-[clamp(56px,2rem+2.92vw,104px)] flex w-full flex-col items-center gap-6">
          <p className="text-[14px]/[19px] text-site-ink-2">
            Support for development ecosystems you already use
          </p>
          <ul className="grid w-[min(1100px,100%)] grid-cols-[repeat(5,minmax(0,44px))] justify-center gap-x-[clamp(4px,3vw,28px)] gap-y-[18px] lg:flex lg:justify-between">
            {tools.map((name, i) => (
              <li key={name} className="flex w-full min-w-0 flex-col items-center justify-center gap-1 lg:w-11">
                <Mark index={i} className="size-[30px] max-sm:size-[26px]" />
                <span className="max-w-full break-words text-[10px] text-site-ink-2 text-center">{name}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
      <Skyline />
    </section>
  );
}

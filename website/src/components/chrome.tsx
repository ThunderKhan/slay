"use client";
import { useState, useEffect, useLayoutEffect, useRef } from "react";
import Link from "next/link";
import { ArrowRight, ArrowUpRight, Menu, X } from "lucide-react";
import Image from "next/image";
import { installGuide } from "./install";

export function Brand({ size = 32, onClick }: { size?: number; onClick?: () => void }) {
  const [wordmarkUnavailable, setWordmarkUnavailable] = useState(false);
  const width = Math.round(size * 3.8);
  return (
    <Link
      href="/"
      prefetch={false}
      aria-label="SLAY home"
      onClick={onClick}
      className="inline-flex w-fit items-center"
      style={{ gap: size * 0.26 }}
    >
      {wordmarkUnavailable ? (
        <span aria-hidden="true" className="inline-flex flex-none items-center font-semibold tracking-[-0.04em] leading-none text-site-ink" style={{ width, height: size, fontSize: size * 0.75 }}>SLAY</span>
      ) : (
        <Image src="/assets/wordmark.svg" alt="SLAY" width={width} height={size} unoptimized priority onError={() => setWordmarkUnavailable(true)} />
      )}

    </Link>
  );
}
export function Header({ path = "/" }) {
  const [open, toggle] = useState(false),
    menu = useRef<HTMLButtonElement>(null),
    head = useRef<HTMLElement>(null),
    menuPanel = useRef<HTMLDivElement>(null);
  const signin = "https://github.com/ThunderKhan/slay";
  const links = [
    ["Preview", "#preview"],
    ["Workflow", "#workflow"],
    ["Benchmarks", "#benchmarks"],
    ["Docs", "https://github.com/ThunderKhan/slay/blob/720ff8f9668ac4c7c8050a9ef7b3e59a90721311/docs/CLI_QUICK_REFERENCE.md"],
  ];
  useEffect(() => {
    if (!open) return;
    function close(e: PointerEvent) {
      if (!head.current?.contains(e.target as Node)) toggle(false);
    }
    function esc(e: KeyboardEvent) {
      if (e.key === "Escape") {
        toggle(false);
        menu.current?.focus();
      }
    }
    const desktop = window.matchMedia("(min-width: 960px)");
    function closeOnDesktop() {
      if (desktop.matches) toggle(false);
    }
    function closeOnNavigation() {
      // Browser Back/Forward and direct fragment navigation are exits too.
      toggle(false);
    }
    desktop.addEventListener("change", closeOnDesktop);
    window.addEventListener("popstate", closeOnNavigation);
    window.addEventListener("hashchange", closeOnNavigation);
    document.addEventListener("pointerdown", close);
    document.addEventListener("keydown", esc);
    return () => {
      desktop.removeEventListener("change", closeOnDesktop);
      window.removeEventListener("popstate", closeOnNavigation);
      window.removeEventListener("hashchange", closeOnNavigation);
      document.removeEventListener("pointerdown", close);
      document.removeEventListener("keydown", esc);
    };
  }, [open]);
  useLayoutEffect(() => {
    if (!open) return;
    const header = head.current;
    const panel = menuPanel.current;
    if (!header || !panel) return;
    const viewport = window.visualViewport;
    // The announcement can still be above the sticky header, and text zoom
    // changes its height. Fit the open panel to the actual remaining viewport.
    function fit() {
      if (!header || !panel) return;
      const bottom = viewport ? viewport.offsetTop + viewport.height : window.innerHeight;
      const height = Math.max(0, bottom - header.getBoundingClientRect().bottom);
      const cap = `${height}px`;
      if (panel.style.maxHeight !== cap) panel.style.maxHeight = cap;
    }
    fit();
    window.addEventListener("scroll", fit, { passive: true });
    window.addEventListener("resize", fit);
    viewport?.addEventListener("resize", fit);
    viewport?.addEventListener("scroll", fit, { passive: true });
    const observer = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(fit);
    observer?.observe(header);
    return () => {
      window.removeEventListener("scroll", fit);
      window.removeEventListener("resize", fit);
      viewport?.removeEventListener("resize", fit);
      viewport?.removeEventListener("scroll", fit);
      observer?.disconnect();
    };
  }, [open]);
  return (
    <>
      {(
        <div role="region" aria-label="Announcement">
          <Link
            href="https://github.com/ThunderKhan/slay/pull/28"
            className="group relative z-60 flex min-h-10 items-center justify-center gap-[14px] px-4 py-2 text-center text-[13px]/[18px] text-site-pale-3 max-sm:gap-2.5"
          >
            <b className="font-semibold text-white">Preview</b>
            <span className="h-[14px] w-px bg-site-mark-dark" />
            <span className="max-sm:hidden">
              SLAY is in development. Follow the native integration work.
            </span>
            <span className="sm:hidden max-[375px]:flex-[1_1_0%]">SLAY development preview.</span>
            <span className="inline-flex items-center gap-1.5 font-medium whitespace-nowrap text-white max-[375px]:whitespace-normal">
              Follow progress
              <ArrowRight
                size={13}
                className="motion-safe:transition-transform duration-200 ease-out motion-safe:group-hover:translate-x-0.5"
              />
            </span>
          </Link>
        </div>
      )}
      <header
        ref={head}
        className="sticky top-0 z-50 bg-white"
        onBlur={(e) => {
          // A non-modal disclosure must not stay over another focused control.
          if (open && !e.currentTarget.contains(e.relatedTarget)) toggle(false);
        }}
      >
        <div className="site-wrap flex h-14 items-center justify-between gap-4 md:h-12">
          <div className="flex items-center gap-8">
            <div className="h-[34px]">
              <Brand onClick={() => toggle(false)} />
            </div>
            <nav
              aria-label="Main"
              className="hidden items-center gap-1 min-[960px]:flex"
            >
              {links.map(([l, u]) => (
                <Link
                  key={l}
                  href={u}
                  prefetch={u.startsWith("#") ? false : undefined}
                  className={
                    "inline-flex h-8 items-center rounded-[7px] px-2.5 text-[14px]/[19px] hover:bg-site-pale " +
                    (path === u ? "bg-site-pale" : "")
                  }
                >
                  {l}
                </Link>
              ))}
            </nav>
          </div>
          <div className="flex items-center gap-2 text-[14px]/none font-medium whitespace-nowrap">
            <Link
              className="hidden h-[34px] items-center rounded-[8px] border border-transparent px-[13px] hover:bg-site-pale min-[960px]:inline-flex"
              href={signin}
            >
              GitHub
            </Link>
            <Link
              className="inline-flex h-[34px] items-center rounded-[8px] border border-site-pale-2 px-[13px] hover:bg-site-pale hover:border-site-pale-3"
              href="#install"
              prefetch={false}
              onClick={() => toggle(false)}
              aria-label="Install preview"
            >
              <span className="hidden min-[375px]:inline">Install preview</span>
              <span className="min-[375px]:hidden" aria-hidden="true">Install</span>
            </Link>
            <button
              className="grid size-[34px] place-items-center rounded-[8px] border border-site-pale-2 min-[960px]:hidden"
              ref={menu}
              onClick={() => toggle(!open)}
              aria-expanded={open}
              aria-label={open ? "Close menu" : "Menu"}
            >
              {open ? <X size={18} /> : <Menu size={18} />}
            </button>
          </div>
        </div>
        {open && (
          <div ref={menuPanel} className="absolute inset-x-0 top-full max-h-[calc(100dvh-100%)] overflow-auto scroll-py-[6px] border-y border-site-rule bg-white [box-shadow:2px_4px_12px_0_rgba(0,0,0,0.08)] min-[960px]:hidden">
            <nav
              aria-label="Mobile"
              className="site-wrap divide-y divide-site-rule py-[10px]"
            >
              {[...links, ["GitHub", signin]].map(([l, u]) => (
                <Link
                  key={l}
                  href={u}
                  prefetch={u.startsWith("#") ? false : undefined}
                  onClick={() => toggle(false)}
                  className="flex h-12 items-center text-[16px]"
                >
                  {l}
                </Link>
              ))}
            </nav>
          </div>
        )}
      </header>
    </>
  );
}
const columns = {
  Docs: {
    Quickstart: "#install",
    "Native terminal": "#preview",
    "Workflow": "#workflow",
    "Benchmarks": "#benchmarks",
    "Install guide": installGuide,
    "CLI guide": "https://github.com/ThunderKhan/slay/blob/720ff8f9668ac4c7c8050a9ef7b3e59a90721311/docs/CLI_QUICK_REFERENCE.md",
  },
  Project: {
    GitHub: "https://github.com/ThunderKhan/slay",
    Progress: "https://github.com/ThunderKhan/slay/pull/28",
    "Platform support": "#platforms",
    License: "https://github.com/ThunderKhan/slay/blob/main/LICENSE",
  },
};
export function Footer() {
  const [wordmarkUnavailable, setWordmarkUnavailable] = useState(false);
  return (
    <footer className="bg-white pt-6 pb-10 text-site-ink">
      <div className="site-wrap">
        <div className="grid gap-10 pt-11 pb-14 text-[14px]/[19px] min-[900px]:grid-cols-[1fr_auto]">
          <div className="flex flex-col gap-[14px]">
            <Brand size={32} />
            <p className="text-site-ink-2">
              A native developer cleanup tool.
            </p>
            <Link
              href="https://github.com/ThunderKhan/slay/pull/28"
              className="mt-2.5 inline-flex w-fit items-center gap-2 text-[13px]/[18px] underline-offset-3 before:size-[9px] before:bg-site-cobalt hover:underline"
            >
              Development preview
            </Link>
          </div>
          <nav
            aria-label="Resources"
            className="grid grid-cols-2 gap-10 min-[900px]:grid-cols-[200px_200px]"
          >
            {Object.entries(columns).map(([title, links]) => (
              <div key={title}>
                <h2 className="font-semibold">{title}</h2>
                <ul className="mt-3 flex flex-col gap-3 text-site-ink-2 max-[900px]:mt-0 max-[900px]:gap-0">
                  {Object.entries(links).map(([l, u]) => {
                    const ResourceLink = u === "#platforms" ? "a" : Link;
                    return (
                      <li key={l}>
                        <ResourceLink className="hover:text-site-ink max-[900px]:flex max-[900px]:min-h-11 max-[900px]:items-center" href={u} {...(u.startsWith("#") && u !== "#platforms" ? { prefetch: false as const } : {})}>
                          {l}
                        </ResourceLink>
                      </li>
                    );
                  })}

                </ul>
              </div>
            ))}
          </nav>
        </div>
        {wordmarkUnavailable ? (
          <span role="img" aria-label="SLAY" className="mb-[clamp(32px,4vw,56px)] flex aspect-[19/5] w-[min(100%,1152px)] items-center text-[clamp(2.5rem,10vw,9rem)] font-semibold tracking-[-0.04em] leading-none text-site-ink">SLAY</span>
        ) : (
          <Image src="/assets/wordmark.svg" width={380} height={100} alt="SLAY" unoptimized className="mb-[clamp(32px,4vw,56px)] block h-auto w-[min(100%,1152px)]" onError={() => setWordmarkUnavailable(true)} />
        )}
        <div className="flex flex-wrap items-center justify-between gap-4 border-t border-site-rule pt-5 text-[13px]/[18px] text-site-ink-2">
          <nav
            aria-label="Legal"
            className="flex flex-wrap items-center gap-x-[22px] gap-y-2.5"
          >
            <span>© 2026 SLAY</span>
            <Link href="https://github.com/ThunderKhan/slay/blob/main/LICENSE">MIT license</Link>
          </nav>
          <Link href="https://github.com/ThunderKhan/slay" className="inline-flex items-center gap-1 hover:underline">
            View source <ArrowUpRight size={12} strokeWidth={1.5} aria-hidden="true" focusable="false" />
          </Link>
        </div>
      </div>
    </footer>
  );
}

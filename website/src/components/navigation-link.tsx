"use client";

import Link from "next/link";
import type { ComponentPropsWithoutRef, MouseEvent } from "react";

type NavigationProps = ComponentPropsWithoutRef<"a"> & { href: string };

// Share a single animation across header and footer links. A new navigation,
// direct user input or browser history traversal always wins over an old one.
let cancelActiveScroll: (() => void) | undefined;

function destinationTop(target: HTMLElement) {
  const root = document.documentElement;
  const scroller = document.scrollingElement ?? root;
  const styles = getComputedStyle(root);
  const targetStyles = getComputedStyle(target);
  const headerHeight = document.querySelector("header")?.getBoundingClientRect().height ?? 0;
  const padding = Math.max(headerHeight, Number.parseFloat(styles.scrollPaddingBlockStart) || 0);
  const margin = Number.parseFloat(targetStyles.scrollMarginBlockStart) || 0;
  const destination = window.scrollY + target.getBoundingClientRect().top - padding - margin;
  return Math.max(0, Math.min(scroller.scrollHeight - root.clientHeight, destination));
}

function moveTo(top: number) {
  window.scrollTo({ top, left: window.scrollX, behavior: "instant" });
}

function animateTo(target: HTMLElement) {
  cancelActiveScroll?.();

  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const start = window.scrollY;
  const distance = Math.abs(destinationTop(target) - start);
  const revealDestination = () => {
    moveTo(destinationTop(target));
    target.focus({ preventScroll: true });
  };

  if (motion.matches || distance < 2) {
    revealDestination();
    return;
  }

  // Fast response, then a gentle cubic deceleration. Bound time rather than
  // speed so short and long section jumps both feel purposeful.
  const duration = Math.min(1100, Math.max(320, 260 + Math.sqrt(distance) * 8));
  const started = performance.now();
  let frame = 0;
  const interruptionEvents = ["wheel", "touchstart", "pointerdown", "popstate", "hashchange"] as const;
  const scrollKeys = new Set(["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "PageUp", "PageDown", "Home", "End", " ", "Tab", "Escape"]);

  function cancel() {
    cancelAnimationFrame(frame);
    interruptionEvents.forEach((event) => window.removeEventListener(event, cancel));
    window.removeEventListener("keydown", keydown);
    motion.removeEventListener("change", onMotionChange);
    if (cancelActiveScroll === cancel) cancelActiveScroll = undefined;
  }
  function keydown(event: KeyboardEvent) {
    if (scrollKeys.has(event.key)) cancel();
  }
  function onMotionChange(event: MediaQueryListEvent) {
    if (event.matches) {
      cancel();
      revealDestination();
    }
  }
  function tick(now: number) {
    const progress = Math.max(0, Math.min(1, (now - started) / duration));
    if (progress === 1) {
      cancel();
      revealDestination();
    } else {
      const eased = 1 - Math.pow(1 - progress, 3);
      // Remeasure in case fonts, layout or viewport dimensions change in flight.
      moveTo(start + (destinationTop(target) - start) * eased);
      frame = requestAnimationFrame(tick);
    }
  }

  cancelActiveScroll = cancel;
  interruptionEvents.forEach((event) => window.addEventListener(event, cancel, { passive: true }));
  window.addEventListener("keydown", keydown);
  motion.addEventListener("change", onMotionChange);
  frame = requestAnimationFrame(tick);
}

export function NavigationLink({ href, onClick, ...props }: NavigationProps) {
  if (!href.startsWith("#")) return <Link href={href} onClick={onClick} {...props} />;

  function handleClick(event: MouseEvent<HTMLAnchorElement>) {
    // Ordinary anchors still work without JavaScript, on modifier/middle
    // clicks, with downloads, and when another handler already canceled.
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey ||
        (event.currentTarget.target && event.currentTarget.target !== "_self") || event.currentTarget.hasAttribute("download")) return;

    onClick?.(event);
    if (event.defaultPrevented) return;

    let id: string;
    try {
      id = decodeURIComponent(href.slice(1));
    } catch {
      return;
    }
    const target = document.getElementById(id);
    if (!target) return;

    cancelActiveScroll?.();
    try {
      // Preserve shareable URLs and normal back/forward history without
      // assigning location.hash (which would jump before animation starts).
      if (window.location.hash !== href) window.history.pushState(null, "", href);
    } catch {
      return; // Let the native anchor navigate if history is unavailable.
    }

    event.preventDefault();
    animateTo(target);
  }

  return <a href={href} onClick={handleClick} {...props} />;
}

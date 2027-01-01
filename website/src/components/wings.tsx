"use client";
import { useEffect, useRef } from "react";

// The original decorative shimmer keeps its animation clock while paused.
// Start from the static initial pattern even before hydration or without IO.
export function Wings({ closing = false }: { closing?: boolean }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const element = ref.current;
    if (!element || typeof IntersectionObserver !== "function") return;

    let inView = false;
    const sync = () => {
      element.toggleAttribute(
        "data-shimmer-running",
        inView && document.visibilityState === "visible",
      );
    };
    const observer = new IntersectionObserver(([entry]) => {
      inView = entry.isIntersecting && entry.intersectionRatio > 0;
      sync();
    });
    observer.observe(element);
    document.addEventListener("visibilitychange", sync);
    return () => {
      observer.disconnect();
      document.removeEventListener("visibilitychange", sync);
      element.removeAttribute("data-shimmer-running");
    };
  }, []);

  return <div ref={ref} className={closing ? "wings closing" : "wings"} aria-hidden />;
}

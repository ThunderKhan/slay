import "./globals.css";
import type { Metadata } from "next";
export const metadata: Metadata = {
  title: "SLAY — Native developer cleanup preview",
  robots: { index: false, follow: false },
  description:
    "A source-build preview of SLAY, a native cleanup tool written in Blood. Scan build and dependency folders locally and review candidates before removal.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link
          rel="preload"
          as="font"
          href="/fonts/zalando.woff2"
          crossOrigin="anonymous"
        />
        <link
          rel="preload"
          as="font"
          href="/fonts/ubuntu.woff2"
          crossOrigin="anonymous"
        />
      </head>
      <body className="antialiased">{children}</body>
    </html>
  );
}

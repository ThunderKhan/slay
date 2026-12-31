import "./globals.css";
import type { Metadata } from "next";
export const metadata: Metadata = {
  title: "SLAY — Find what takes up space",
  robots: { index: false, follow: false },
  description:
    "A native developer cleanup tool written in Blood. Scan, review and preview cleanup locally.",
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

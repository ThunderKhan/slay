import "./globals.css";
import type { Metadata } from "next";
const title = "SLAY — Find what takes up space. Keep what matters.";
const description = "A native developer cleanup tool written in Blood. Scan dependency, cache and build folders, review space usage, and decide what to keep.";
const socialImage = "/assets/social-card.jpg";
export const metadata: Metadata = {
  metadataBase: new URL("https://slay-cli.vercel.app"),
  title,
  description,
  robots: { index: false, follow: false },
  alternates: { canonical: "/" },
  openGraph: {
    title,
    description,
    url: "/",
    siteName: "SLAY",
    type: "website",
    locale: "en_US",
    images: [{ url: socialImage, width: 1200, height: 630, alt: "SLAY katana wordmark on a dark graphite and crimson background. Reclaim space on your terms." }],
  },
  twitter: {
    card: "summary_large_image",
    title,
    description,
    images: [{ url: socialImage, alt: "SLAY katana wordmark. Reclaim space on your terms." }],
  },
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

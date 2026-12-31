import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  devIndicators: false,
  experimental: { cpus: 2 },
  output: "export", images: { unoptimized: true },
};

export default nextConfig;

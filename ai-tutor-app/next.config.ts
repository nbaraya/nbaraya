import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  outputFileTracingIncludes: {
    "/api/chat": ["./content/system-prompt.md"],
  },
};

export default nextConfig;

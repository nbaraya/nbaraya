import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Reasoning Rounds",
  description: "A clinical reasoning coach for internal medicine residents. Synthetic cases only.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

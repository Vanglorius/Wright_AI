import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CreatorPulse — AI-Powered Creator Revenue Optimizer",
  description:
    "Unified AI analytics pipeline that synthesizes your YouTube data into actionable revenue intelligence.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50">{children}</body>
    </html>
  );
}

import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";
import { Providers } from "./providers";
import { ActiveLink } from "@/components/ActiveLink";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
});

export const metadata: Metadata = {
  title: "FreightFlow -- Carrier Operations",
  description: "Multi-agent carrier operations platform",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body
        className={`${inter.variable} ${jetbrainsMono.variable} font-sans antialiased bg-[#0A0A0A] text-[#FAFAFA]`}
      >
        <Providers>
          <nav className="border-b border-[#1A1A1A] px-6 py-3 flex items-center justify-between">
            <div className="flex items-center gap-6">
              <Link
                href="/"
                className="font-mono text-sm font-bold tracking-wider text-[#22C55E]"
              >
                FREIGHTFLOW
              </Link>
              <ActiveLink href="/">Loads</ActiveLink>
              <ActiveLink href="/calls">Calls</ActiveLink>
              <ActiveLink href="/analytics">Analytics</ActiveLink>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-[#22C55E] animate-pulse" />
              <span className="text-xs text-[#A1A1AA] font-mono">LIVE</span>
            </div>
          </nav>
          <main className="p-6">{children}</main>
        </Providers>
      </body>
    </html>
  );
}

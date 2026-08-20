"use client";

import "./globals.css";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import {
  Shield,
  Search,
  Network,
  Database,
  FileText,
  Lock,
  Award,
  Settings as SettingsIcon,
  Menu,
  X,
  Activity,
  Terminal
} from "lucide-react";

const navItems = [
  { name: "Dashboard", href: "/", icon: Activity },
  { name: "Investigations", href: "/investigations", icon: Search },
  { name: "3D Network", href: "/network", icon: Network },
  { name: "Evidence", href: "/evidence", icon: Database },
  { name: "Reports", href: "/reports", icon: FileText },
  { name: "AI Security", href: "/ai-security", icon: Lock },
  { name: "Evaluation", href: "/evaluation", icon: Award },
  { name: "Settings", href: "/settings", icon: SettingsIcon },
];

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <html lang="en" className="dark bg-black">
      <body className="min-h-screen bg-black text-white antialiased flex flex-col font-sans selection:bg-white selection:text-black">
        {/* Top Command Bar */}
        <header className="sticky top-0 z-50 bg-black/95 backdrop-blur-md border-b border-[rgba(255,255,255,0.10)] px-4 lg:px-8 py-3">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            {/* Logo */}
            <Link href="/" className="flex items-center gap-2.5 group">
              <div className="w-7 h-7 bg-white rounded flex items-center justify-center text-black font-black text-xs tracking-tighter">
                SX
              </div>
              <div className="flex flex-col">
                <span className="text-sm font-bold tracking-tight text-white group-hover:text-neutral-200 transition-colors">
                  SENTINEL-X
                </span>
                <span className="text-[10px] text-[#A3A3A3] font-mono leading-none">
                  AI SOC WORKSTATION
                </span>
              </div>
            </Link>

            {/* Desktop Navigation */}
            <nav className="hidden xl:flex items-center gap-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded text-xs font-medium transition-all ${
                      isActive
                        ? "bg-white text-black font-semibold shadow-sm"
                        : "text-[#A3A3A3] hover:text-white hover:bg-[rgba(255,255,255,0.05)]"
                    }`}
                  >
                    <Icon className="w-3.5 h-3.5" />
                    <span>{item.name}</span>
                  </Link>
                );
              })}
            </nav>

            {/* Status Indicator & Mobile Toggle */}
            <div className="flex items-center gap-3">
              <div className="hidden sm:flex items-center gap-2 px-2.5 py-1 rounded bg-[#0A0A0A] border border-[rgba(255,255,255,0.08)] text-[11px] font-mono">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
                <span className="text-[#A3A3A3]">RANGE:</span>
                <span className="text-white font-semibold">ONLINE</span>
              </div>

              {/* Mobile Hamburger Button */}
              <button
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className="xl:hidden p-1.5 rounded text-[#A3A3A3] hover:text-white hover:bg-[rgba(255,255,255,0.05)] border border-[rgba(255,255,255,0.10)]"
                aria-label="Toggle navigation menu"
              >
                {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
              </button>
            </div>
          </div>

          {/* Mobile Navigation Drawer */}
          {mobileMenuOpen && (
            <nav className="xl:hidden mt-3 pt-3 border-t border-[rgba(255,255,255,0.08)] grid grid-cols-2 gap-1 pb-2">
              {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={() => setMobileMenuOpen(false)}
                    className={`flex items-center gap-2 px-3 py-2 rounded text-xs font-medium ${
                      isActive
                        ? "bg-white text-black font-semibold"
                        : "text-[#A3A3A3] hover:text-white hover:bg-[rgba(255,255,255,0.05)]"
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.name}</span>
                  </Link>
                );
              })}
            </nav>
          )}
        </header>

        {/* Main Content Area */}
        <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 lg:p-8">
          {children}
        </main>

        {/* Executive Footer */}
        <footer className="border-t border-[rgba(255,255,255,0.08)] bg-black px-4 lg:px-8 py-4 mt-auto text-xs text-[#A3A3A3]">
          <div className="max-w-7xl mx-auto flex flex-col sm:flex-row justify-between items-center gap-2">
            <div className="flex items-center gap-2">
              <span className="font-bold text-white">SENTINEL-X</span>
              <span>— Autonomous AI SOC Investigator & Adversarial Security Lab</span>
            </div>
            <div className="font-mono text-[11px]">
              VERSION 1.0.0 | PURE-BLACK EXECUTIVE EDITION
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}

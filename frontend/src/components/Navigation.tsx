"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { 
  ShieldAlert, 
  Search, 
  Network, 
  FileText, 
  Lock, 
  BarChart3, 
  FolderSearch 
} from "lucide-react";

const navItems = [
  { name: "Dashboard", href: "/", icon: ShieldAlert },
  { name: "Investigations", href: "/investigations", icon: Search },
  { name: "Network", href: "/network", icon: Network },
  { name: "Evidence", href: "/evidence", icon: FolderSearch },
  { name: "Reports", href: "/reports", icon: FileText },
  { name: "AI Security", href: "/ai-security", icon: Lock },
  { name: "Evaluation", href: "/evaluation", icon: BarChart3 },
];

export default function Navigation() {
  const pathname = usePathname();

  return (
    <aside className="w-64 bg-[#000000] border-r border-[rgba(255,255,255,0.10)] min-h-screen flex flex-col justify-between p-4">
      <div>
        <div className="flex items-center gap-3 px-3 py-4 mb-6 border-b border-[rgba(255,255,255,0.10)]">
          <div className="w-8 h-8 rounded bg-white text-black font-bold flex items-center justify-center text-lg tracking-wider">
            SX
          </div>
          <div>
            <h1 className="font-bold text-white tracking-wide text-sm">SENTINEL-X</h1>
            <p className="text-[11px] text-[#A3A3A3]">AI SOC & Security Lab</p>
          </div>
        </div>

        <nav className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 px-3 py-2.5 rounded text-sm transition-colors ${
                  isActive
                    ? "bg-[#171717] text-white font-medium border-l-2 border-white"
                    : "text-[#A3A3A3] hover:text-white hover:bg-[#0A0A0A]"
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{item.name}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="border-t border-[rgba(255,255,255,0.10)] pt-4 px-3 text-[11px] text-[#A3A3A3] flex justify-between">
        <span>Phase 1 Architecture</span>
        <span className="text-emerald-500">System Ready</span>
      </div>
    </aside>
  );
}

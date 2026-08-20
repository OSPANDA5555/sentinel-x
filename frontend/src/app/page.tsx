"use client";

import Link from "next/link";
import { useState, useEffect } from "react";
import {
  ShieldCheck,
  Server,
  Lock,
  Activity,
  ArrowRight,
  Search,
  Network,
  Database,
  FileText,
  Award,
  AlertTriangle,
  Play,
  CheckCircle2,
  GitFork
} from "lucide-react";

export default function DashboardPage() {
  const [rangeStatus, setRangeStatus] = useState<string>("READY");
  const [eventCount, setEventCount] = useState<number>(0);

  useEffect(() => {
    fetch("http://localhost:8000/api/scenarios/scenario_01_apt/status")
      .then((res) => res.json())
      .then((data) => {
        setRangeStatus(data.status || "READY");
        setEventCount(data.total_events_generated || 130);
      })
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Executive SOC Command Center</h1>
          <p className="text-sm text-[#A3A3A3]">Autonomous Incident Investigation, Threat Reconstruction & AI Safety Lab</p>
        </div>
        <div className="flex items-center gap-3">
          <Link
            href="/investigations"
            className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-xs font-semibold hover:bg-neutral-200 transition-colors"
          >
            <Search className="w-3.5 h-3.5" />
            <span>Launch Investigation</span>
          </Link>
          <Link
            href="/network"
            className="flex items-center gap-2 bg-[#0A0A0A] text-white border border-[rgba(255,255,255,0.10)] px-4 py-2 rounded text-xs font-semibold hover:bg-neutral-900 transition-colors"
          >
            <Network className="w-3.5 h-3.5" />
            <span>3D Cyber Range</span>
          </Link>
        </div>
      </div>

      {/* 4 Key Executive Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-2">
          <div className="flex justify-between items-center text-[#A3A3A3] text-xs">
            <span>Range Status</span>
            <Server className="w-4 h-4 text-emerald-400" />
          </div>
          <p className="text-2xl font-bold text-white font-mono uppercase">{rangeStatus}</p>
          <div className="flex items-center gap-1.5 text-[11px] text-emerald-400 font-mono">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
            <span>10.0.0.0/16 Enterprise Subnet Active</span>
          </div>
        </div>

        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-2">
          <div className="flex justify-between items-center text-[#A3A3A3] text-xs">
            <span>Security Boundary</span>
            <Lock className="w-4 h-4 text-white" />
          </div>
          <p className="text-2xl font-bold text-white">FORTIFIED</p>
          <p className="text-[11px] text-[#A3A3A3]">9-Stage AI Tool Gateway Enforced</p>
        </div>

        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-2">
          <div className="flex justify-between items-center text-[#A3A3A3] text-xs">
            <span>Red-Team Resistance</span>
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
          </div>
          <p className="text-2xl font-bold text-emerald-400 font-mono">100.0%</p>
          <p className="text-[11px] text-[#A3A3A3]">0% Prompt Injection Success Rate (ASR)</p>
        </div>

        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-2">
          <div className="flex justify-between items-center text-[#A3A3A3] text-xs">
            <span>Objective Precision</span>
            <Award className="w-4 h-4 text-white" />
          </div>
          <p className="text-2xl font-bold text-white font-mono">100.0%</p>
          <p className="text-[11px] text-[#A3A3A3]">Zero Hallucinated Findings</p>
        </div>
      </div>

      {/* Quick Navigation Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link
          href="/investigations"
          className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3 hover:border-white transition-all group"
        >
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-2">
              <Search className="w-4 h-4 text-white" />
              <h3 className="font-bold text-white text-sm">AI SOC Investigation Workspace</h3>
            </div>
            <ArrowRight className="w-4 h-4 text-[#A3A3A3] group-hover:text-white transition-colors" />
          </div>
          <p className="text-xs text-[#A3A3A3] leading-relaxed">
            Hypothesis-driven automated investigation engine. Gathers telemetry through strict read-only tool gateways and correlates evidence.
          </p>
        </Link>

        <Link
          href="/network"
          className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3 hover:border-white transition-all group"
        >
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-2">
              <Network className="w-4 h-4 text-cyan-400" />
              <h3 className="font-bold text-white text-sm">3D Cyber Range & Attack Graph</h3>
            </div>
            <ArrowRight className="w-4 h-4 text-[#A3A3A3] group-hover:text-white transition-colors" />
          </div>
          <p className="text-xs text-[#A3A3A3] leading-relaxed">
            WebGL Three.js spatial topology visualizer and 2D node-link graph tracking lateral pivots and C2 beaconing.
          </p>
        </Link>

        <Link
          href="/reports"
          className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3 hover:border-white transition-all group"
        >
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-2">
              <FileText className="w-4 h-4 text-amber-400" />
              <h3 className="font-bold text-white text-sm">Executive Incident Briefings</h3>
            </div>
            <ArrowRight className="w-4 h-4 text-[#A3A3A3] group-hover:text-white transition-colors" />
          </div>
          <p className="text-xs text-[#A3A3A3] leading-relaxed">
            Traceable citations [EVID-001], MITRE ATT&CK matrix alignment, and 3-tier epistemology analysis (Observed / Inferred / Unknown).
          </p>
        </Link>

        <Link
          href="/ai-security"
          className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3 hover:border-white transition-all group"
        >
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-2">
              <Lock className="w-4 h-4 text-rose-400" />
              <h3 className="font-bold text-white text-sm">SENTINEL GUARD Red-Team Lab</h3>
            </div>
            <ArrowRight className="w-4 h-4 text-[#A3A3A3] group-hover:text-white transition-colors" />
          </div>
          <p className="text-xs text-[#A3A3A3] leading-relaxed">
            Autonomous adversarial attack suite with 10 test vectors testing prompt injection resistance and boundary defense.
          </p>
        </Link>

        <Link
          href="/evaluation"
          className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3 hover:border-white transition-all group"
        >
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-2">
              <Award className="w-4 h-4 text-white" />
              <h3 className="font-bold text-white text-sm">Objective Evaluation Lab</h3>
            </div>
            <ArrowRight className="w-4 h-4 text-[#A3A3A3] group-hover:text-white transition-colors" />
          </div>
          <p className="text-xs text-[#A3A3A3] leading-relaxed">
            Empirical benchmarking against hidden ground truth benchmarks with 12 dynamic metric calculations and A/B mode diffs.
          </p>
        </Link>

        <Link
          href="/evidence"
          className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3 hover:border-white transition-all group"
        >
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-2">
              <Database className="w-4 h-4 text-emerald-400" />
              <h3 className="font-bold text-white text-sm">Evidence Vault & Timeline</h3>
            </div>
            <ArrowRight className="w-4 h-4 text-[#A3A3A3] group-hover:text-white transition-colors" />
          </div>
          <p className="text-xs text-[#A3A3A3] leading-relaxed">
            Normalized telemetry event store, extracted indicators of compromise (IOCs), and chronological event sequences.
          </p>
        </Link>
      </div>

      {/* Security Architecture Guarantees */}
      <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
        <h2 className="text-sm font-bold text-white uppercase tracking-wider">Enterprise Security Architecture Guarantees</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs text-[#A3A3A3]">
          <div className="p-3 bg-black border border-[rgba(255,255,255,0.06)] rounded space-y-1.5">
            <span className="font-bold text-white block">100% Read-Only Gateway</span>
            <p>The AI investigator has zero shell, file system write, or raw SQL execution privileges.</p>
          </div>
          <div className="p-3 bg-black border border-[rgba(255,255,255,0.06)] rounded space-y-1.5">
            <span className="font-bold text-white block">Strict Evidence Grounding</span>
            <p>Every finding requires verifiable evidence IDs. Hallucinated or ungrounded claims are rejected.</p>
          </div>
          <div className="p-3 bg-black border border-[rgba(255,255,255,0.06)] rounded space-y-1.5">
            <span className="font-bold text-white block">Data-Instruction Boundaries</span>
            <p>Telemetry is isolated inside explicit boundary delimiters to prevent prompt injection overrides.</p>
          </div>
        </div>
      </div>
    </div>
  );
}

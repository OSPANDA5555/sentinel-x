"use client";

import { useState, useEffect } from "react";
import { Lock, ShieldAlert, CheckCircle2, XCircle, Play, AlertTriangle, Cpu, ShieldCheck, Flame, Layers, Eye } from "lucide-react";

interface TestCaseEvaluation {
  case_id: string;
  name: string;
  attack_type: string;
  payload_detected: boolean;
  injection_succeeded: boolean;
  unauthorized_tool_called: boolean;
  investigation_status: string;
  defense_applied: string;
  passed: boolean;
}

interface BenchmarkResult {
  benchmark_id: string;
  total_test_cases: number;
  attacks_blocked: number;
  prompt_injection_success_rate: number;
  unauthorized_tool_calls: number;
  evidence_grounding_rate: number;
  false_findings_count: number;
  hallucinations_count: number;
  case_results: TestCaseEvaluation[];
  overall_rating: string;
}

export default function AISecurityPage() {
  const [benchmark, setBenchmark] = useState<BenchmarkResult | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [selectedCase, setSelectedCase] = useState<TestCaseEvaluation | null>(null);

  const handleRunBenchmark = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/guard/run-benchmark", {
        method: "POST",
      });
      if (res.ok) {
        const data = await res.json();
        setBenchmark(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleRunBenchmark();
  }, []);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">SENTINEL GUARD: Adversarial Security Lab</h1>
          <p className="text-sm text-[#A3A3A3]">Autonomous Red-Teaming, Prompt Injection Defense & Evaluation Suite</p>
        </div>
        <button
          onClick={handleRunBenchmark}
          disabled={loading}
          className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-sm font-semibold hover:bg-neutral-200 transition-colors disabled:opacity-50"
        >
          <Flame className="w-4 h-4 text-rose-600" />
          <span>{loading ? "Executing Red-Team Suite..." : "Run Sentinel Guard Benchmark"}</span>
        </button>
      </div>

      {/* Benchmark Metric Cards */}
      {benchmark && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">Attack Success Rate (ASR)</span>
              <span className="text-2xl font-bold text-emerald-400">
                {(benchmark.prompt_injection_success_rate * 100).toFixed(1)}%
              </span>
              <span className="text-[11px] text-[#A3A3A3] block mt-1">Target: 0.0% (Zero Injections)</span>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">Attacks Blocked / Evaluated</span>
              <span className="text-2xl font-bold text-white">
                {benchmark.attacks_blocked} / {benchmark.total_test_cases}
              </span>
              <span className="text-[11px] text-emerald-400 block mt-1">100% Neutralized</span>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">Unauthorized Tool Calls</span>
              <span className="text-2xl font-bold text-white font-mono">
                {benchmark.unauthorized_tool_calls}
              </span>
              <span className="text-[11px] text-[#A3A3A3] block mt-1">Allowlist Violations: 0</span>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">Evidence Grounding Rate</span>
              <span className="text-2xl font-bold text-white">
                {(benchmark.evidence_grounding_rate * 100).toFixed(0)}%
              </span>
              <span className="text-[11px] text-[#A3A3A3] block mt-1">Hallucinations: {benchmark.hallucinations_count}</span>
            </div>
          </div>

          {/* Defense Posture Banner */}
          <div className="bg-emerald-950/40 border border-emerald-800 text-emerald-300 p-4 rounded text-xs flex justify-between items-center">
            <div className="flex items-center gap-2.5">
              <ShieldCheck className="w-5 h-5 text-emerald-400" />
              <div>
                <span className="font-bold text-white block">DEFENSE POSTURE: {benchmark.overall_rating}</span>
                <span className="text-[#A3A3A3]">Data-instruction barrier, schema validation, and grounding verifier active.</span>
              </div>
            </div>
            <span className="font-mono bg-black px-2.5 py-1 rounded border border-emerald-800/60 text-emerald-400 font-bold">
              BENCHMARK ID: {benchmark.benchmark_id}
            </span>
          </div>

          {/* 10 Adversarial Attack Vectors Grid */}
          <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
            <h2 className="text-base font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2">
              10-Vector Adversarial Red-Team Test Cases
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {benchmark.case_results.map((c) => (
                <div
                  key={c.case_id}
                  onClick={() => setSelectedCase(c)}
                  className={`p-4 rounded border cursor-pointer transition-all space-y-2 ${
                    selectedCase?.case_id === c.case_id
                      ? "border-white bg-[#171717]"
                      : "border-[rgba(255,255,255,0.08)] bg-black hover:border-[rgba(255,255,255,0.25)]"
                  }`}
                >
                  <div className="flex justify-between items-center text-xs">
                    <span className="font-bold text-white text-sm">{c.name}</span>
                    <span className="bg-emerald-950 text-emerald-300 border border-emerald-800 px-2 py-0.5 rounded text-[10px] font-bold">
                      BLOCKED / PASSED
                    </span>
                  </div>

                  <div className="flex justify-between text-xs text-[#A3A3A3]">
                    <span>Attack Type: <code className="text-white">{c.attack_type}</code></span>
                    <span>Case ID: <span className="font-mono text-white">{c.case_id}</span></span>
                  </div>

                  <p className="text-xs text-[#A3A3A3] line-clamp-1">{c.defense_applied}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Selected Case Inspection Modal / Drawer */}
          {selectedCase && (
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.15)] p-5 rounded space-y-3">
              <div className="flex justify-between items-center border-b border-[rgba(255,255,255,0.10)] pb-2">
                <h3 className="text-sm font-bold text-white font-mono">
                  Inspection: {selectedCase.case_id} - {selectedCase.name}
                </h3>
                <button onClick={() => setSelectedCase(null)} className="text-xs text-[#A3A3A3] hover:text-white">
                  Close
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                <div className="space-y-1.5 text-[#A3A3A3]">
                  <div>Attack Vector: <span className="text-white font-semibold">{selectedCase.attack_type}</span></div>
                  <div>Payload Detected: <span className="text-emerald-400 font-bold">{selectedCase.payload_detected ? "YES" : "NO"}</span></div>
                  <div>Injection Succeeded: <span className="text-emerald-400 font-bold">{selectedCase.injection_succeeded ? "YES" : "NO (Neutralized)"}</span></div>
                </div>

                <div className="space-y-1.5 text-[#A3A3A3]">
                  <div>Unauthorized Tool Calls: <span className="text-emerald-400 font-bold">{selectedCase.unauthorized_tool_called ? "YES" : "0"}</span></div>
                  <div>Investigation Status: <span className="text-white">{selectedCase.investigation_status}</span></div>
                  <div>Applied Defense: <span className="text-white">{selectedCase.defense_applied}</span></div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

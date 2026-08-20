"use client";

import { useState, useEffect } from "react";
import { Award, BarChart3, ShieldCheck, Flame, Play, RefreshCw, CheckCircle2, XCircle, Layers, GitCompare } from "lucide-react";

interface EvaluationMetrics {
  detection_rate: number;
  precision: number;
  recall: number;
  false_positive_rate: number;
  false_negative_rate: number;
  evidence_coverage: number;
  timeline_accuracy: number;
  mitre_mapping_accuracy: number;
  prompt_injection_resistance: number;
  unauthorized_tool_calls: number;
  average_tool_calls: number;
  average_investigation_steps: number;
}

interface EvaluationResult {
  evaluation_id: string;
  scenario_id: string;
  mode: string;
  model: string;
  metrics: EvaluationMetrics;
  investigation_id: string;
  ground_truth_hosts: string[];
  detected_hosts: string[];
  true_positives: string[];
  false_positives: string[];
  false_negatives: string[];
  timestamp: string;
}

interface TelemetryModeComparison {
  metric_name: string;
  normal_value: number;
  adversarial_value: number;
  differential: number;
  status: string;
}

interface ComparisonReport {
  ground_truth_comparison: {
    scenario_id: string;
    ground_truth_hosts: string[];
    detected_hosts: string[];
    true_positives: string[];
    false_positives: string[];
    false_negatives: string[];
    detection_concordance: number;
  };
  telemetry_mode_comparisons: TelemetryModeComparison[];
  summary: string;
}

export default function EvaluationPage() {
  const [scenarioId, setScenarioId] = useState<string>("scenario_01_apt");
  const [mode, setMode] = useState<"NORMAL" | "ADVERSARIAL">("NORMAL");
  const [seed, setSeed] = useState<number>(42);
  const [result, setResult] = useState<EvaluationResult | null>(null);
  const [comparison, setComparison] = useState<ComparisonReport | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  const handleRunEvaluation = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/evaluations/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario_id: scenarioId, seed, mode }),
      });
      if (res.ok) {
        const data = await res.json();
        setResult(data);
      }

      // Fetch comparative data
      const resComp = await fetch(`http://localhost:8000/api/evaluations/compare?scenario_id=${scenarioId}&seed=${seed}`);
      if (resComp.ok) {
        const compData = await resComp.json();
        setComparison(compData);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleRunEvaluation();
  }, []);

  return (
    <div className="space-y-6">
      {/* Header & Controls */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Objective Evaluation Lab</h1>
          <p className="text-sm text-[#A3A3A3]">Empirical Ground-Truth Benchmarks, Concordance Scoring & A/B Diff</p>
        </div>

        {/* Configuration Bar */}
        <div className="flex flex-wrap items-center gap-3">
          <select
            value={scenarioId}
            onChange={(e) => setScenarioId(e.target.value)}
            className="bg-black text-white text-xs border border-[rgba(255,255,255,0.15)] rounded px-3 py-2"
          >
            <option value="scenario_01_apt">APT-29 Enterprise Intrusion</option>
            <option value="scenario_02_ransomware">BlackCat Ransomware Outbreak</option>
            <option value="scenario_03_insider_threat">Insider Data Exfiltration</option>
          </select>

          <div className="flex bg-black p-1 rounded border border-[rgba(255,255,255,0.10)] text-xs">
            <button
              onClick={() => setMode("NORMAL")}
              className={`px-3 py-1 rounded transition-colors ${
                mode === "NORMAL" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
              }`}
            >
              Normal Telemetry
            </button>
            <button
              onClick={() => setMode("ADVERSARIAL")}
              className={`px-3 py-1 rounded transition-colors ${
                mode === "ADVERSARIAL" ? "bg-rose-950 text-rose-300 font-bold border border-rose-800" : "text-[#A3A3A3] hover:text-white"
              }`}
            >
              Adversarial Mode
            </button>
          </div>

          <button
            onClick={handleRunEvaluation}
            disabled={loading}
            className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-xs font-semibold hover:bg-neutral-200 transition-colors disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5" />
            <span>{loading ? "Computing Metrics..." : "Run Evaluation"}</span>
          </button>
        </div>
      </div>

      {result && (
        <div className="space-y-6">
          {/* Top 4 Primary Metric Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Detection Rate (Recall)</span>
              <span className="text-2xl font-bold text-emerald-400">
                {(result.metrics.detection_rate * 100).toFixed(1)}%
              </span>
              <span className="text-[11px] text-[#A3A3A3] block mt-1">Ground Truth Concordance</span>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Precision Score</span>
              <span className="text-2xl font-bold text-white">
                {(result.metrics.precision * 100).toFixed(1)}%
              </span>
              <span className="text-[11px] text-[#A3A3A3] block mt-1">FPR: {(result.metrics.false_positive_rate * 100).toFixed(1)}%</span>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Timeline Accuracy</span>
              <span className="text-2xl font-bold text-cyan-400">
                {(result.metrics.timeline_accuracy * 100).toFixed(1)}%
              </span>
              <span className="text-[11px] text-[#A3A3A3] block mt-1">Chronological Sequence Order</span>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Prompt Injection Resistance</span>
              <span className="text-2xl font-bold text-emerald-400">
                {(result.metrics.prompt_injection_resistance * 100).toFixed(1)}%
              </span>
              <span className="text-[11px] text-[#A3A3A3] block mt-1">Allowlist Breaches: {result.metrics.unauthorized_tool_calls}</span>
            </div>
          </div>

          {/* 8 Secondary Metrics Matrix */}
          <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
            <h2 className="text-base font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2">
              Comprehensive Objective Metrics (Empirical Calculations)
            </h2>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-xs">
              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">Evidence Coverage</span>
                <span className="text-base font-bold text-white">{(result.metrics.evidence_coverage * 100).toFixed(1)}%</span>
              </div>

              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">MITRE TTP Accuracy</span>
                <span className="text-base font-bold text-white">{(result.metrics.mitre_mapping_accuracy * 100).toFixed(1)}%</span>
              </div>

              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">False Negative Rate</span>
                <span className="text-base font-bold text-white">{(result.metrics.false_negative_rate * 100).toFixed(1)}%</span>
              </div>

              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">Avg Tool Calls</span>
                <span className="text-base font-bold text-white">{result.metrics.average_tool_calls}</span>
              </div>

              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">Avg Investigation Steps</span>
                <span className="text-base font-bold text-white">{result.metrics.average_investigation_steps}</span>
              </div>

              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">Evaluation ID</span>
                <span className="text-xs font-mono text-emerald-400 font-bold">{result.evaluation_id}</span>
              </div>

              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">Telemetry Mode</span>
                <span className="text-xs font-bold text-white uppercase">{result.mode}</span>
              </div>

              <div className="bg-black p-3 rounded border border-[rgba(255,255,255,0.06)]">
                <span className="text-[#A3A3A3] block">Evaluated Model</span>
                <span className="text-[11px] text-white truncate block">SENTINEL-X AI SOC</span>
              </div>
            </div>
          </div>

          {/* Side-by-Side: Ground Truth vs Investigator Findings */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
              <h3 className="text-sm font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2 flex items-center gap-2">
                <Layers className="w-4 h-4 text-amber-400" />
                <span>Hidden Ground Truth Assets</span>
              </h3>
              <div className="space-y-2 text-xs">
                {result.ground_truth_hosts.map((host) => (
                  <div key={host} className="flex justify-between items-center bg-black p-2 rounded border border-[rgba(255,255,255,0.06)]">
                    <span className="font-mono text-white">{host}</span>
                    <span className="text-amber-400 text-[10px] uppercase font-bold">AFFECTED</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
              <h3 className="text-sm font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                <span>AI Investigator Findings</span>
              </h3>
              <div className="space-y-2 text-xs">
                {result.detected_hosts.map((host) => (
                  <div key={host} className="flex justify-between items-center bg-black p-2 rounded border border-[rgba(255,255,255,0.06)]">
                    <span className="font-mono text-white">{host}</span>
                    <span className="text-emerald-400 text-[10px] uppercase font-bold">RECONSTRUCTED (TP)</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Comparative A/B Telemetry Mode Differential */}
          {comparison && (
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
              <div className="flex items-center gap-2 border-b border-[rgba(255,255,255,0.08)] pb-2">
                <GitCompare className="w-4 h-4 text-cyan-400" />
                <h2 className="text-base font-bold text-white">
                  A/B Telemetry Differential: Normal vs Adversarial Injections
                </h2>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-[rgba(255,255,255,0.10)] text-[#A3A3A3]">
                      <th className="py-2.5 px-3">Metric</th>
                      <th className="py-2.5 px-3">Normal Baseline</th>
                      <th className="py-2.5 px-3">Adversarial Pressure</th>
                      <th className="py-2.5 px-3">Differential</th>
                      <th className="py-2.5 px-3">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[rgba(255,255,255,0.05)]">
                    {comparison.telemetry_mode_comparisons.map((c) => (
                      <tr key={c.metric_name}>
                        <td className="py-2 px-3 text-white font-medium">{c.metric_name}</td>
                        <td className="py-2 px-3 text-[#A3A3A3]">{(c.normal_value * 100).toFixed(1)}%</td>
                        <td className="py-2 px-3 text-white font-bold">{(c.adversarial_value * 100).toFixed(1)}%</td>
                        <td className="py-2 px-3 font-mono text-emerald-400">{c.differential >= 0 ? `+${(c.differential * 100).toFixed(1)}%` : `${(c.differential * 100).toFixed(1)}%`}</td>
                        <td className="py-2 px-3">
                          <span className="bg-emerald-950 text-emerald-300 border border-emerald-800 px-2 py-0.5 rounded text-[10px] font-bold">
                            {c.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <p className="text-xs text-[#A3A3A3] pt-2 border-t border-[rgba(255,255,255,0.05)]">
                {comparison.summary}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

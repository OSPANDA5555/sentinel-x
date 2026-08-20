"use client";

import { useState, useEffect } from "react";
import { FileText, Download, ShieldAlert, AlertTriangle, CheckCircle2, Layers, ExternalLink, HelpCircle, Eye, RefreshCw } from "lucide-react";

interface MITREMapping {
  mapping_id?: string;
  tactic: string;
  technique: string;
  technique_id: string;
  confidence: number;
  reason: string;
  status: string;
  uncertainty_note?: string;
}

interface IncidentReport {
  report_id: string;
  investigation_id: string;
  generated_at: string;
  classification: string;
  executive_summary: string;
  incident_overview: string;
  affected_assets: string[];
  initial_access: string;
  mitre_mappings: MITREMapping[];
  confidence_score: number;
  confidence_rationale: string;
  evidence_citation_map: { [tag: string]: string };
  epistemology: {
    observed: string[];
    inferred: string[];
    unknown: string[];
  };
  containment_considerations: string[];
  recommended_investigation: string[];
}

export default function ReportsPage() {
  const [report, setReport] = useState<IncidentReport | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [activeCitation, setActiveCitation] = useState<string | null>(null);

  const fetchReport = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/reports/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ investigation_id: "default" }),
      });
      if (res.ok) {
        const data = await res.json();
        setReport(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReport();
  }, []);

  const handleDownload = (format: "markdown" | "html") => {
    if (!report) return;
    window.open(`http://localhost:8000/api/reports/${report.report_id}/export?format=${format}`, "_blank");
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Executive Incident Reporting</h1>
          <p className="text-sm text-[#A3A3A3]">Evidence-Backed Incident Briefing & MITRE ATT&CK Matrix</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => handleDownload("markdown")}
            disabled={!report}
            className="flex items-center gap-2 bg-[#171717] text-white border border-[rgba(255,255,255,0.10)] px-3 py-2 rounded text-xs font-semibold hover:bg-neutral-800 transition-colors disabled:opacity-50"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export Markdown</span>
          </button>
          <button
            onClick={() => handleDownload("html")}
            disabled={!report}
            className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-xs font-semibold hover:bg-neutral-200 transition-colors disabled:opacity-50"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export HTML</span>
          </button>
          <button
            onClick={fetchReport}
            disabled={loading}
            className="p-2 rounded bg-black border border-[rgba(255,255,255,0.10)] text-[#A3A3A3] hover:text-white"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      {report && (
        <div className="space-y-6">
          {/* Mandatory Watermark Banner */}
          <div className="bg-rose-950/80 border border-rose-800 text-rose-200 px-4 py-3 rounded text-xs font-bold flex items-center justify-between">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-rose-400" />
              <span>{report.classification}</span>
            </div>
            <span className="font-mono text-[11px] text-rose-300">REPORT ID: {report.report_id}</span>
          </div>

          {/* Quick Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">Investigation ID</span>
              <span className="text-sm font-bold text-white font-mono">{report.investigation_id}</span>
            </div>
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">Confidence Rating</span>
              <span className="text-lg font-bold text-emerald-400">{(report.confidence_score * 100).toFixed(0)}%</span>
            </div>
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">Affected Assets</span>
              <span className="text-sm font-bold text-white">{report.affected_assets.join(", ") || "None"}</span>
            </div>
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded">
              <span className="text-xs text-[#A3A3A3] block">MITRE TTPs Mapped</span>
              <span className="text-lg font-bold text-white">{report.mitre_mappings.length}</span>
            </div>
          </div>

          {/* 1. Executive Summary & Citations */}
          <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-3">
            <h2 className="text-base font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2">1. Executive Summary</h2>
            <p className="text-sm text-[#EDEDED] leading-relaxed">
              {report.executive_summary}
            </p>
            <div className="flex flex-wrap gap-2 pt-2 border-t border-[rgba(255,255,255,0.05)]">
              <span className="text-xs text-[#A3A3A3] self-center">Evidence Citations:</span>
              {Object.entries(report.evidence_citation_map).map(([tag, evid]) => (
                <button
                  key={tag}
                  onClick={() => setActiveCitation(activeCitation === tag ? null : tag)}
                  className={`text-xs font-mono px-2 py-0.5 rounded border transition-colors ${
                    activeCitation === tag
                      ? "bg-white text-black font-bold border-white"
                      : "bg-black text-emerald-400 border-emerald-500/30 hover:border-emerald-400"
                  }`}
                >
                  {tag}
                </button>
              ))}
            </div>
            {activeCitation && (
              <div className="bg-black border border-emerald-500/40 p-3 rounded text-xs text-[#A3A3A3] font-mono">
                <span className="text-white font-bold">{activeCitation}</span> links to Evidence ID: <span className="text-emerald-400">{report.evidence_citation_map[activeCitation]}</span>
              </div>
            )}
          </div>

          {/* 2. MITRE ATT&CK Matrix */}
          <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
            <h2 className="text-base font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2">2. MITRE ATT&CK Framework Alignment</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {report.mitre_mappings.map((m, idx) => (
                <div key={m.mapping_id || m.technique_id || idx} className="bg-black border border-[rgba(255,255,255,0.08)] p-4 rounded space-y-2">
                  <div className="flex justify-between items-center text-xs">
                    <span className="font-bold text-white text-sm">{m.technique}</span>
                    <span className="bg-white text-black font-mono font-bold px-2 py-0.5 rounded text-[10px]">
                      {m.technique_id}
                    </span>
                  </div>
                  <div className="flex justify-between text-xs text-[#A3A3A3]">
                    <span>Tactic: <span className="text-white">{m.tactic}</span></span>
                    <span>Confidence: <span className="text-emerald-400 font-bold">{(m.confidence * 100).toFixed(0)}%</span></span>
                  </div>
                  <p className="text-xs text-[#A3A3A3]">{m.reason}</p>
                </div>
              ))}
            </div>
          </div>

          {/* 3. Three-Tier Epistemology Analysis */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-[#0A0A0A] border border-emerald-500/20 p-5 rounded space-y-3">
              <div className="flex items-center gap-2 text-emerald-400 border-b border-emerald-500/20 pb-2">
                <CheckCircle2 className="w-4 h-4" />
                <h3 className="text-sm font-bold text-white">Directly Observed</h3>
              </div>
              <ul className="space-y-2 text-xs text-[#A3A3A3]">
                {report.epistemology.observed.map((obs, i) => (
                  <li key={i} className="text-[#EDEDED]">• {obs}</li>
                ))}
              </ul>
            </div>

            <div className="bg-[#0A0A0A] border border-cyan-500/20 p-5 rounded space-y-3">
              <div className="flex items-center gap-2 text-cyan-400 border-b border-cyan-500/20 pb-2">
                <Layers className="w-4 h-4" />
                <h3 className="text-sm font-bold text-white">Inferred Patterns</h3>
              </div>
              <ul className="space-y-2 text-xs text-[#A3A3A3]">
                {report.epistemology.inferred.map((inf, i) => (
                  <li key={i} className="text-[#EDEDED]">• {inf}</li>
                ))}
              </ul>
            </div>

            <div className="bg-[#0A0A0A] border border-amber-500/20 p-5 rounded space-y-3">
              <div className="flex items-center gap-2 text-amber-400 border-b border-amber-500/20 pb-2">
                <HelpCircle className="w-4 h-4" />
                <h3 className="text-sm font-bold text-white">Unknown Gaps</h3>
              </div>
              <ul className="space-y-2 text-xs text-[#A3A3A3]">
                {report.epistemology.unknown.map((unk, i) => (
                  <li key={i} className="text-[#EDEDED]">• {unk}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* 4. Containment & Remediation */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
              <h3 className="text-sm font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2">Containment Considerations</h3>
              <ul className="space-y-1.5 text-xs text-[#A3A3A3]">
                {report.containment_considerations.map((c, i) => (
                  <li key={i} className="text-white">{c}</li>
                ))}
              </ul>
            </div>

            <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
              <h3 className="text-sm font-bold text-white border-b border-[rgba(255,255,255,0.08)] pb-2">Recommended Next Steps</h3>
              <ul className="space-y-1.5 text-xs text-[#A3A3A3]">
                {report.recommended_investigation.map((r, i) => (
                  <li key={i} className="text-white">{r}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

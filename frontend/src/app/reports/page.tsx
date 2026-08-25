"use client";

import { useState } from "react";
import { FileText, Download, ShieldAlert, Award, FileCode, CheckCircle2, AlertCircle, HelpCircle } from "lucide-react";
import { api } from "@/lib/api";

interface IncidentReport {
  report_id: string;
  title: string;
  generated_at: string;
  analyst_review_status: string;
  sections: {
    executive_summary?: string;
    incident_overview?: string;
    affected_assets?: string;
    initial_access?: string;
    attack_timeline?: string;
    attack_graph?: string;
    evidence?: string;
    indicators?: string;
    mitre_attack?: string;
    confidence_assessment?: string;
    uncertainties?: string;
    recommended_investigation?: string;
    containment_recommendations?: string;
  };
  citations: Array<{ citation_id: string; description: string; raw_reference: string }>;
  mitre_mappings: Array<{
    tactic: string;
    technique: string;
    technique_id: string;
    confidence: number;
    evidence_id: string;
  }>;
  epistemology: {
    observed: string[];
    inferred: string[];
    unknown: string[];
  };
}

export default function ReportsPage() {
  const [report, setReport] = useState<IncidentReport | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  const handleGenerateReport = async () => {
    setLoading(true);
    try {
      const data = await api.generateReport("default");
      setReport(data as IncidentReport);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleExport = (format: "markdown" | "html") => {
    if (!report) return;
    if (typeof window !== "undefined") {
      const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `incident_report_${report.report_id}.${format === "html" ? "html" : "md"}`;
      a.click();
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Executive Incident Reporting</h1>
          <p className="text-sm text-[#A3A3A3]">14-Section Structured Briefings, MITRE ATT&CK Mapping & Citation Index</p>
        </div>

        <button
          onClick={handleGenerateReport}
          disabled={loading}
          className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-xs font-semibold hover:bg-neutral-200 transition-colors disabled:opacity-50"
        >
          <FileText className="w-3.5 h-3.5" />
          <span>{loading ? "Synthesizing Report..." : "Generate Incident Report"}</span>
        </button>
      </div>

      {!report ? (
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-12 rounded text-center text-[#A3A3A3] space-y-3">
          <p className="text-white font-medium text-base">No Incident Report Generated</p>
          <p className="text-xs max-w-md mx-auto">
            Click "Generate Incident Report" to synthesize grounded telemetry evidence into an executive briefing.
          </p>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Header Metadata Banner */}
          <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-3">
              <div>
                <span className="text-[10px] font-mono bg-rose-950 text-rose-300 border border-rose-800 px-2 py-0.5 rounded font-bold uppercase tracking-wider">
                  {report.analyst_review_status}
                </span>
                <h2 className="text-lg font-bold text-white mt-2">{report.title}</h2>
                <span className="text-xs text-[#A3A3A3] font-mono">Report ID: {report.report_id} | Generated: {new Date(report.generated_at).toLocaleString()}</span>
              </div>

              <div className="flex gap-2">
                <button
                  onClick={() => handleExport("markdown")}
                  className="flex items-center gap-1.5 bg-black border border-[rgba(255,255,255,0.15)] text-white px-3 py-1.5 rounded text-xs hover:border-white transition-colors"
                >
                  <FileCode className="w-3.5 h-3.5" />
                  <span>Export MD</span>
                </button>
                <button
                  onClick={() => handleExport("html")}
                  className="flex items-center gap-1.5 bg-black border border-[rgba(255,255,255,0.15)] text-white px-3 py-1.5 rounded text-xs hover:border-white transition-colors"
                >
                  <Download className="w-3.5 h-3.5" />
                  <span>Export HTML</span>
                </button>
              </div>
            </div>
          </div>

          {/* Epistemology Breakdown */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-2">
              <div className="flex items-center gap-1.5 text-xs text-emerald-400 font-bold uppercase">
                <CheckCircle2 className="w-4 h-4" />
                <span>Observed Facts ({report.epistemology.observed.length})</span>
              </div>
              <ul className="space-y-1 text-xs text-[#A3A3A3]">
                {report.epistemology.observed.map((item, i) => (
                  <li key={i} className="text-white">• {item}</li>
                ))}
              </ul>
            </div>

            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-2">
              <div className="flex items-center gap-1.5 text-xs text-amber-400 font-bold uppercase">
                <AlertCircle className="w-4 h-4" />
                <span>Inferred Analysis ({report.epistemology.inferred.length})</span>
              </div>
              <ul className="space-y-1 text-xs text-[#A3A3A3]">
                {report.epistemology.inferred.map((item, i) => (
                  <li key={i} className="text-white">• {item}</li>
                ))}
              </ul>
            </div>

            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-2">
              <div className="flex items-center gap-1.5 text-xs text-cyan-400 font-bold uppercase">
                <HelpCircle className="w-4 h-4" />
                <span>Uncertainties ({report.epistemology.unknown.length})</span>
              </div>
              <ul className="space-y-1 text-xs text-[#A3A3A3]">
                {report.epistemology.unknown.map((item, i) => (
                  <li key={i} className="text-white">• {item}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* MITRE ATT&CK Mapping Table */}
          <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
            <h3 className="text-sm font-bold text-white uppercase tracking-wider border-b border-[rgba(255,255,255,0.08)] pb-2">
              MITRE ATT&CK Matrix Alignment
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-[rgba(255,255,255,0.10)] text-[#A3A3A3]">
                    <th className="pb-2">Tactic</th>
                    <th className="pb-2">Technique</th>
                    <th className="pb-2">ID</th>
                    <th className="pb-2">Confidence</th>
                    <th className="pb-2">Evidence Citation</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[rgba(255,255,255,0.05)] text-white">
                  {report.mitre_mappings.map((m, idx) => (
                    <tr key={idx} className="hover:bg-black/50">
                      <td className="py-2.5 font-medium">{m.tactic}</td>
                      <td className="py-2.5">{m.technique}</td>
                      <td className="py-2.5 font-mono text-emerald-400 font-bold">{m.technique_id}</td>
                      <td className="py-2.5 font-mono">{(m.confidence * 100).toFixed(0)}%</td>
                      <td className="py-2.5 font-mono text-cyan-400">{m.evidence_id}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Report Sections */}
          <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4 text-xs text-[#A3A3A3] leading-relaxed">
            {Object.entries(report.sections).map(([secKey, secContent]) => (
              <div key={secKey} className="space-y-1.5">
                <h4 className="font-bold text-white uppercase text-xs tracking-wider">
                  {secKey.replace(/_/g, " ")}
                </h4>
                <p className="text-white whitespace-pre-line">{secContent}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

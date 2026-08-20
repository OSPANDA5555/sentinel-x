"use client";

import { useState, useEffect } from "react";
import { FolderSearch, Clock, ShieldAlert, ListFilter, Cpu, Layers, RefreshCw, Search } from "lucide-react";

interface TimelineEntry {
  entry_id: string;
  timestamp: string;
  phase_or_type: string;
  host: string;
  summary: string;
  evidence_ids: string[];
  raw_reference: string;
}

interface Indicator {
  indicator_id: string;
  type: string;
  value: string;
  context: string;
}

export default function EvidencePage() {
  const [timeline, setTimeline] = useState<TimelineEntry[]>([]);
  const [indicators, setIndicators] = useState<Indicator[]>([]);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<"timeline" | "indicators">("timeline");

  const fetchEvidenceData = async () => {
    setLoading(true);
    try {
      // 1. Extract Evidence
      await fetch("http://localhost:8000/api/evidence/extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ investigation_id: "default" }),
      });

      // 2. Fetch Timeline
      const resTimeline = await fetch("http://localhost:8000/api/evidence/timeline/default");
      if (resTimeline.ok) {
        const data = await resTimeline.json();
        setTimeline(data);
      }

      // 3. Fetch Indicators
      const resIndicators = await fetch("http://localhost:8000/api/evidence/indicators/default");
      if (resIndicators.ok) {
        const data = await resIndicators.json();
        setIndicators(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvidenceData();
  }, []);

  const filteredTimeline = timeline.filter(
    (t) =>
      t.summary.toLowerCase().includes(searchQuery.toLowerCase()) ||
      t.host.toLowerCase().includes(searchQuery.toLowerCase()) ||
      t.phase_or_type.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const filteredIndicators = indicators.filter(
    (i) =>
      i.value.toLowerCase().includes(searchQuery.toLowerCase()) ||
      i.type.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Evidence Vault & Provenance Engine</h1>
          <p className="text-sm text-[#A3A3A3]">Investigation-Ready Evidence, Chronological Timeline & Threat Indicators (IOCs)</p>
        </div>
        <button
          onClick={fetchEvidenceData}
          disabled={loading}
          className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-xs font-semibold hover:bg-neutral-200 transition-colors disabled:opacity-50"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          <span>{loading ? "Correlating Telemetry..." : "Correlate Telemetry"}</span>
        </button>
      </div>

      {/* Search & Tab Switcher Bar */}
      <div className="flex flex-col sm:flex-row justify-between items-stretch sm:items-center bg-[#050505] border border-[rgba(255,255,255,0.10)] p-3 rounded gap-3">
        <div className="flex items-center gap-2 bg-black px-3 py-1.5 rounded border border-[rgba(255,255,255,0.08)] flex-1 max-w-md">
          <Search className="w-3.5 h-3.5 text-[#A3A3A3]" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search timeline events, hosts, indicators..."
            className="bg-transparent text-xs text-white placeholder-[#A3A3A3] focus:outline-none w-full font-mono"
          />
        </div>

        <div className="flex bg-black p-1 rounded border border-[rgba(255,255,255,0.08)] text-xs">
          <button
            onClick={() => setActiveTab("timeline")}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded transition-colors ${
              activeTab === "timeline" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
            }`}
          >
            <Clock className="w-3.5 h-3.5" />
            <span>Timeline ({timeline.length})</span>
          </button>
          <button
            onClick={() => setActiveTab("indicators")}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded transition-colors ${
              activeTab === "indicators" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            <span>Indicators ({indicators.length})</span>
          </button>
        </div>
      </div>

      {/* Tab 1: Chronological Timeline */}
      {activeTab === "timeline" && (
        <div className="space-y-3">
          {filteredTimeline.length === 0 ? (
            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-12 rounded text-center text-[#A3A3A3]">
              <p className="text-white font-medium text-base mb-1">No Timeline Events Match Filter</p>
              <p className="text-xs">Execute a scenario run in the Network tab or click "Correlate Telemetry".</p>
            </div>
          ) : (
            filteredTimeline.map((entry) => (
              <div key={entry.entry_id} className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-2 hover:border-[rgba(255,255,255,0.25)] transition-colors">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-mono text-emerald-400">{new Date(entry.timestamp).toISOString()}</span>
                  <span className="bg-black text-[#A3A3A3] px-2 py-0.5 rounded border border-[rgba(255,255,255,0.10)] font-mono text-[11px]">
                    {entry.host}
                  </span>
                </div>
                <p className="text-sm text-white font-medium">{entry.summary}</p>
                <div className="flex justify-between items-center text-[11px] text-[#A3A3A3] border-t border-[rgba(255,255,255,0.05)] pt-2 mt-2">
                  <span>Phase: <code className="text-white">{entry.phase_or_type}</code></span>
                  <span>Provenance: <code className="text-white">{entry.raw_reference}</code></span>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {/* Tab 2: Threat Indicators (IOCs) */}
      {activeTab === "indicators" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredIndicators.length === 0 ? (
            <div className="col-span-full bg-[#050505] border border-[rgba(255,255,255,0.10)] p-12 rounded text-center text-[#A3A3A3]">
              <p className="text-white font-medium text-base mb-1">No Threat Indicators Found</p>
              <p className="text-xs">Click "Correlate Telemetry" to extract IP, Domain, and Process IOCs.</p>
            </div>
          ) : (
            filteredIndicators.map((ind) => (
              <div key={ind.indicator_id} className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-2">
                <div className="flex justify-between items-center text-xs">
                  <span className="bg-white text-black px-2 py-0.5 rounded text-[10px] font-bold">
                    {ind.type}
                  </span>
                </div>
                <p className="text-xs font-mono text-white font-bold truncate">{ind.value}</p>
                <p className="text-xs text-[#A3A3A3]">{ind.context}</p>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}

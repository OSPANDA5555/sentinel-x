"use client";

import { useState } from "react";
import { Search, ShieldAlert, Cpu, CheckCircle2, AlertCircle, HelpCircle, Layers, Play, Network, Box, Database, Clock, ArrowRight } from "lucide-react";
import Network3DVisualizer from "@/components/Network3DVisualizer";
import AttackGraph2D from "@/components/AttackGraph2D";

interface Step {
  step_id: string;
  iteration: number;
  tool_name: string;
  reasoning_summary: string;
  result_status: string;
  result_count: number;
  evidence_extracted_ids?: string[];
}

interface Finding {
  finding_id: string;
  title: string;
  severity: string;
  description: string;
  mitre_attack_technique?: string;
  supporting_evidence_ids: string[];
  confidence_score: number;
  uncertainty_notes?: string;
}

interface InvestigationState {
  investigation_id: string;
  analyst_question: string;
  status: string;
  iterations_used: number;
  tool_calls_count: number;
  hypothesis?: {
    statement: string;
    target_entity: string;
    status: string;
  };
  hunt_plan?: {
    objectives: string[];
    planned_tool_sequence: string[];
  };
  steps: Step[];
  findings: Finding[];
  confidence: number;
  uncertainty: string;
}

const PRESET_QUESTIONS = [
  "Investigate suspicious activity involving web-server-01.",
  "Investigate unauthorized authentication attempts on auth-server-01.",
  "Investigate database queries and exfiltration on db-server-01.",
  "Investigate anomalous process execution on workstation-01."
];

export default function InvestigationsPage() {
  const [question, setQuestion] = useState<string>("Investigate suspicious activity involving web-server-01.");
  const [state, setState] = useState<InvestigationState | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [visualTab, setVisualTab] = useState<"findings" | "3d" | "2d" | "timeline">("findings");
  const [graphData, setGraphData] = useState<{ nodes: any[]; edges: any[] }>({ nodes: [], edges: [] });

  const handleRunInvestigation = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/investigations/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ analyst_question: question }),
      });
      if (res.ok) {
        const data = await res.json();
        setState(data);
      }

      // Fetch graph data
      const resGraph = await fetch("http://localhost:8000/api/evidence/graph/default");
      if (resGraph.ok) {
        const gData = await resGraph.json();
        setGraphData(gData);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">AI SOC Investigation Workspace</h1>
          <p className="text-sm text-[#A3A3A3]">Autonomous Hypothesis-Driven Investigation, Evidence Grounding & Threat Reconstruction</p>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs font-mono text-[#A3A3A3]">AUTONOMOUS ENGINE:</span>
          <span className="text-xs font-bold text-emerald-400 font-mono bg-emerald-950/80 border border-emerald-800 px-2 py-0.5 rounded">
            ARMED
          </span>
        </div>
      </div>

      {/* Hunt Question & Presets */}
      <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
        <label className="text-xs text-[#A3A3A3] block font-semibold uppercase tracking-wider">
          Analyst Hunt Query
        </label>
        <div className="flex flex-col sm:flex-row gap-3">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Enter hunt query (e.g., Investigate web-server-01)..."
            className="flex-1 bg-black border border-[rgba(255,255,255,0.15)] text-white px-4 py-2.5 rounded text-xs focus:border-white font-mono"
          />
          <button
            onClick={handleRunInvestigation}
            disabled={loading}
            className="flex items-center justify-center gap-2 bg-white text-black px-6 py-2.5 rounded text-xs font-bold hover:bg-neutral-200 transition-colors disabled:opacity-50"
          >
            <Play className="w-4 h-4" />
            <span>{loading ? "Executing Hunt Plan..." : "Execute Investigation"}</span>
          </button>
        </div>

        {/* Question Presets */}
        <div className="flex flex-wrap items-center gap-2 pt-1">
          <span className="text-[11px] text-[#A3A3A3]">Query Presets:</span>
          {PRESET_QUESTIONS.map((q, idx) => (
            <button
              key={idx}
              onClick={() => setQuestion(q)}
              className="text-[11px] text-[#A3A3A3] hover:text-white bg-black border border-[rgba(255,255,255,0.08)] px-2.5 py-1 rounded transition-colors"
            >
              {q.replace("Investigate ", "").replace(".", "")}
            </button>
          ))}
        </div>
      </div>

      {state && (
        <div className="space-y-6">
          {/* Top 4 Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Investigation Status</span>
              <span className="text-lg font-bold text-emerald-400 font-mono">{state.status}</span>
            </div>
            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Iterations / Tool Invocations</span>
              <span className="text-lg font-bold text-white font-mono">{state.iterations_used} / {state.tool_calls_count}</span>
            </div>
            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Confidence Score</span>
              <span className="text-lg font-bold text-white font-mono">{(state.confidence * 100).toFixed(0)}%</span>
            </div>
            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded">
              <span className="text-xs text-[#A3A3A3] block">Hypothesis Validation</span>
              <span className="text-lg font-bold text-white font-mono">{state.hypothesis?.status}</span>
            </div>
          </div>

          {/* Hypothesis & Hunt Plan Row */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
              <h2 className="text-sm font-bold text-white uppercase tracking-wider border-b border-[rgba(255,255,255,0.08)] pb-2">
                Hypothesis & Uncertainty
              </h2>
              <p className="text-xs text-white leading-relaxed font-medium">{state.hypothesis?.statement}</p>
              <div className="space-y-1 text-xs text-[#A3A3A3]">
                <p>Target Entity: <span className="text-white font-mono">{state.hypothesis?.target_entity}</span></p>
                <p>Epistemic Uncertainty: <span className="text-white">{state.uncertainty}</span></p>
              </div>
            </div>

            <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
              <h2 className="text-sm font-bold text-white uppercase tracking-wider border-b border-[rgba(255,255,255,0.08)] pb-2">
                Autonomous Hunt Plan
              </h2>
              <ul className="space-y-1.5 text-xs text-[#A3A3A3]">
                {state.hunt_plan?.objectives.map((obj, i) => (
                  <li key={i} className="text-white flex items-start gap-2">
                    <span className="text-emerald-400 font-bold">•</span>
                    <span>{obj}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Workspace Multi-View Tabs */}
          <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
            <div className="flex flex-wrap justify-between items-center border-b border-[rgba(255,255,255,0.08)] pb-3 gap-3">
              <h2 className="text-sm font-bold text-white uppercase tracking-wider">
                Threat Reconstruction & Visual Workspace
              </h2>

              <div className="flex gap-1 bg-black p-1 rounded border border-[rgba(255,255,255,0.08)] text-xs">
                <button
                  onClick={() => setVisualTab("findings")}
                  className={`px-3 py-1 rounded transition-colors ${
                    visualTab === "findings" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
                  }`}
                >
                  Findings ({state.findings.length})
                </button>
                <button
                  onClick={() => setVisualTab("3d")}
                  className={`flex items-center gap-1 px-3 py-1 rounded transition-colors ${
                    visualTab === "3d" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
                  }`}
                >
                  <Box className="w-3.5 h-3.5" />
                  <span>3D Cyber Range</span>
                </button>
                <button
                  onClick={() => setVisualTab("2d")}
                  className={`flex items-center gap-1 px-3 py-1 rounded transition-colors ${
                    visualTab === "2d" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
                  }`}
                >
                  <Network className="w-3.5 h-3.5" />
                  <span>Attack Graph</span>
                </button>
              </div>
            </div>

            {/* Tab 1: Findings */}
            {visualTab === "findings" && (
              <div className="space-y-4">
                {state.findings.map((f) => (
                  <div key={f.finding_id} className="bg-black border border-[rgba(255,255,255,0.08)] p-5 rounded space-y-3">
                    <div className="flex justify-between items-center text-xs">
                      <span className="font-bold text-white text-sm">{f.title}</span>
                      <span className="bg-rose-950 text-rose-300 border border-rose-800 px-2 py-0.5 rounded text-[10px] font-bold">
                        {f.severity}
                      </span>
                    </div>

                    <p className="text-xs text-[#A3A3A3] leading-relaxed">{f.description}</p>

                    {f.mitre_attack_technique && (
                      <span className="inline-block bg-white text-black text-[10px] font-bold px-2 py-0.5 rounded">
                        MITRE ATT&CK: {f.mitre_attack_technique}
                      </span>
                    )}

                    <div className="text-[11px] text-[#A3A3A3] pt-2 border-t border-[rgba(255,255,255,0.05)]">
                      Supporting Evidence IDs: <code className="text-emerald-400">{f.supporting_evidence_ids.join(", ") || "None"}</code>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Tab 2: 3D Cyber Range */}
            {visualTab === "3d" && (
              <Network3DVisualizer
                attackActive={true}
                selectedHostId={state.hypothesis?.target_entity || "web-server-01"}
              />
            )}

            {/* Tab 3: 2D Attack Graph */}
            {visualTab === "2d" && (
              <AttackGraph2D nodes={graphData.nodes} edges={graphData.edges} />
            )}
          </div>

          {/* Tool Execution Audit Steps */}
          <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-5 rounded space-y-3">
            <h2 className="text-sm font-bold text-white uppercase tracking-wider border-b border-[rgba(255,255,255,0.08)] pb-2">
              Tool Invocation Audit Trail ({state.steps.length} Steps)
            </h2>
            <div className="space-y-2">
              {state.steps.map((st) => (
                <div key={st.step_id} className="bg-black border border-[rgba(255,255,255,0.08)] p-3 rounded text-xs space-y-1.5">
                  <div className="flex justify-between text-[#A3A3A3]">
                    <span className="font-mono text-emerald-400 font-semibold">
                      Iteration {st.iteration}: {st.tool_name}
                    </span>
                    <span className="bg-[#171717] text-white border border-[rgba(255,255,255,0.10)] px-2 py-0.5 rounded text-[10px] font-bold">
                      {st.result_status} ({st.result_count} events)
                    </span>
                  </div>
                  <p className="text-white">{st.reasoning_summary}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

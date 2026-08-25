"use client";

import { useState, useEffect } from "react";
import Network3DVisualizer from "@/components/Network3DVisualizer";
import AttackGraph2D from "@/components/AttackGraph2D";
import { Play, RotateCcw, Box, Network, Activity, ShieldCheck, Server, AlertTriangle } from "lucide-react";
import { api } from "@/lib/api";

export default function NetworkPage() {
  const [activeView, setActiveView] = useState<"3d" | "2d">("3d");
  const [selectedHost, setSelectedHost] = useState<string | null>("web-server-01");
  const [attackActive, setAttackActive] = useState<boolean>(true);
  const [graphData, setGraphData] = useState<{ nodes: any[]; edges: any[] }>({ nodes: [], edges: [] });
  const [running, setRunning] = useState<boolean>(false);
  const [statusMsg, setStatusMsg] = useState<string>("");

  const loadGraphData = async () => {
    try {
      const data = await api.getAttackGraph("default");
      setGraphData(data);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadGraphData();
  }, []);

  const handleRunScenario = async () => {
    setRunning(true);
    setStatusMsg("Executing Scenario 01 (APT-29 Intrusion)...");
    try {
      const data = await api.runScenario("scenario_01_apt", 42);
      setAttackActive(true);
      setStatusMsg(`Scenario completed: ${data.total_events_generated} events generated across 7 hosts.`);
      await loadGraphData();
    } catch (e) {
      setStatusMsg("Failed running scenario.");
    } finally {
      setRunning(false);
    }
  };

  const handleReset = async () => {
    setRunning(true);
    setStatusMsg("Resetting Cyber Range...");
    try {
      await api.resetScenario("scenario_01_apt");
      setAttackActive(false);
      setStatusMsg("Cyber Range reset to clean baseline.");
      await loadGraphData();
    } catch (e) {
      setStatusMsg("Failed resetting scenario.");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header & Controls */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Cyber Range Topology & Attack Graph</h1>
          <p className="text-sm text-[#A3A3A3]">Interactive 3D WebGL Enterprise Network & 2D Incident Reconstruction Graph</p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <div className="flex bg-black p-1 rounded border border-[rgba(255,255,255,0.10)] text-xs">
            <button
              onClick={() => setActiveView("3d")}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded transition-colors ${
                activeView === "3d" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
              }`}
            >
              <Box className="w-3.5 h-3.5" />
              <span>3D Cyber Range</span>
            </button>
            <button
              onClick={() => setActiveView("2d")}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded transition-colors ${
                activeView === "2d" ? "bg-[#262626] text-white font-bold" : "text-[#A3A3A3] hover:text-white"
              }`}
            >
              <Network className="w-3.5 h-3.5" />
              <span>2D Attack Graph</span>
            </button>
          </div>

          <button
            onClick={handleRunScenario}
            disabled={running}
            className="flex items-center gap-1.5 bg-white text-black px-3.5 py-1.5 rounded text-xs font-semibold hover:bg-neutral-200 transition-colors disabled:opacity-50"
          >
            <Play className="w-3.5 h-3.5 fill-black" />
            <span>Simulate APT-29</span>
          </button>

          <button
            onClick={handleReset}
            disabled={running}
            className="flex items-center gap-1.5 bg-[#0A0A0A] text-[#A3A3A3] hover:text-white border border-[rgba(255,255,255,0.10)] px-3 py-1.5 rounded text-xs transition-colors disabled:opacity-50"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Reset Range</span>
          </button>
        </div>
      </div>

      {statusMsg && (
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.15)] text-white text-xs px-4 py-2 rounded flex items-center justify-between font-mono">
          <span>{statusMsg}</span>
          <span className="text-[10px] text-emerald-400 font-bold uppercase">RANGE SYNCHRONIZED</span>
        </div>
      )}

      {/* Main Visual Canvas */}
      {activeView === "3d" ? (
        <Network3DVisualizer
          attackActive={attackActive}
          selectedHostId={selectedHost}
          onSelectHost={(hId) => setSelectedHost(hId)}
        />
      ) : (
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
          <div className="flex justify-between items-center border-b border-[rgba(255,255,255,0.08)] pb-3">
            <div>
              <h2 className="text-sm font-bold text-white uppercase tracking-wider">
                Multi-Hop Incident Attack Graph
              </h2>
              <p className="text-xs text-[#A3A3A3]">
                Nodes represent IP, Host, User, Process, Domain, Service, and Events. Edges show proven relationships.
              </p>
            </div>
            <span className="text-xs font-mono bg-black text-emerald-400 border border-emerald-800 px-2 py-0.5 rounded font-bold">
              {graphData.nodes.length} NODES | {graphData.edges.length} EDGES
            </span>
          </div>

          <AttackGraph2D nodes={graphData.nodes} edges={graphData.edges} />
        </div>
      )}
    </div>
  );
}

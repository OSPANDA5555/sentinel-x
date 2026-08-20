"use client";

import { useState, useEffect } from "react";
import { Server, Shield, Monitor, Cpu, Play, RotateCcw, Activity, Box, GitFork, Grid } from "lucide-react";
import Network3DVisualizer from "@/components/Network3DVisualizer";
import AttackGraph2D from "@/components/AttackGraph2D";

interface Host {
  hostname: string;
  ip: string;
  role: string;
  os: string;
  subnet: string;
  type: "server" | "workstation" | "gateway";
}

const hosts: Host[] = [
  { hostname: "web-server-01", ip: "10.0.1.10", role: "Public Web Gateway", os: "Ubuntu 22.04 LTS", subnet: "10.0.1.0/24", type: "server" },
  { hostname: "auth-server-01", ip: "10.0.1.20", role: "Active Directory / Kerberos", os: "Windows Server 2022", subnet: "10.0.1.0/24", type: "server" },
  { hostname: "db-server-01", ip: "10.0.1.30", role: "PostgreSQL Database", os: "Debian 12", subnet: "10.0.1.0/24", type: "server" },
  { hostname: "jump-host-01", ip: "10.0.1.5", role: "Bastion Jump Host", os: "Ubuntu 22.04 LTS", subnet: "10.0.1.0/24", type: "gateway" },
  { hostname: "siem-server", ip: "10.0.1.100", role: "Central SIEM & Log Collector", os: "Rocky Linux 9", subnet: "10.0.1.0/24", type: "server" },
  { hostname: "workstation-01", ip: "10.0.2.50", role: "Finance Desktop", os: "Windows 11 Enterprise", subnet: "10.0.2.0/24", type: "workstation" },
  { hostname: "workstation-02", ip: "10.0.2.51", role: "IT Support Workstation", os: "Windows 11 Enterprise", subnet: "10.0.2.0/24", type: "workstation" },
];

export default function NetworkPage() {
  const [activeTab, setActiveTab] = useState<"3d" | "2d" | "matrix">("3d");
  const [scenarioStatus, setScenarioStatus] = useState<string>("IDLE");
  const [eventsGenerated, setEventsGenerated] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(false);
  const [graphData, setGraphData] = useState<{ nodes: any[]; edges: any[] }>({ nodes: [], edges: [] });
  const [selectedHostId, setSelectedHostId] = useState<string | null>(null);

  const fetchGraphData = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/evidence/graph/default");
      if (res.ok) {
        const data = await res.json();
        setGraphData(data);
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchGraphData();
  }, []);

  const handleRunScenario = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/scenarios/scenario_01_apt/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ seed: 42 }),
      });
      if (res.ok) {
        const data = await res.json();
        setScenarioStatus(data.status);
        setEventsGenerated(data.total_events_generated);
        await fetchGraphData();
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleResetScenario = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/scenarios/scenario_01_apt/reset", {
        method: "POST",
      });
      if (res.ok) {
        const data = await res.json();
        setScenarioStatus(data.status);
        setEventsGenerated(0);
        await fetchGraphData();
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Attack Reconstruction & Cyber Range</h1>
          <p className="text-sm text-[#A3A3A3]">3D WebGL Topology, 2D Attack Graph & Deterministic Scenario Control</p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleRunScenario}
            disabled={loading}
            className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-sm font-semibold hover:bg-neutral-200 transition-colors disabled:opacity-50"
          >
            <Play className="w-4 h-4" />
            <span>Run APT Scenario</span>
          </button>
          <button
            onClick={handleResetScenario}
            disabled={loading}
            className="flex items-center gap-2 bg-[#171717] text-white border border-[rgba(255,255,255,0.10)] px-4 py-2 rounded text-sm font-semibold hover:bg-neutral-800 transition-colors disabled:opacity-50"
          >
            <RotateCcw className="w-4 h-4" />
            <span>Reset Range</span>
          </button>
        </div>
      </div>

      <div className="flex justify-between items-center bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-3 rounded text-xs">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <Activity className="w-4 h-4 text-emerald-500" />
            <span className="text-[#A3A3A3]">Scenario:</span>
            <span className="font-semibold text-white uppercase">{scenarioStatus}</span>
          </div>
          <div className="text-[#A3A3A3]">
            Events: <span className="text-white font-mono">{eventsGenerated}</span>
          </div>
        </div>

        {/* View Mode Tabs */}
        <div className="flex gap-1 bg-black p-1 rounded border border-[rgba(255,255,255,0.08)]">
          <button
            onClick={() => setActiveTab("3d")}
            className={`flex items-center gap-1.5 px-3 py-1 rounded text-xs transition-colors ${
              activeTab === "3d" ? "bg-[#262626] text-white font-semibold" : "text-[#A3A3A3] hover:text-white"
            }`}
          >
            <Box className="w-3.5 h-3.5" />
            <span>3D Cyber Range</span>
          </button>
          <button
            onClick={() => setActiveTab("2d")}
            className={`flex items-center gap-1.5 px-3 py-1 rounded text-xs transition-colors ${
              activeTab === "2d" ? "bg-[#262626] text-white font-semibold" : "text-[#A3A3A3] hover:text-white"
            }`}
          >
            <GitFork className="w-3.5 h-3.5" />
            <span>2D Attack Graph</span>
          </button>
          <button
            onClick={() => setActiveTab("matrix")}
            className={`flex items-center gap-1.5 px-3 py-1 rounded text-xs transition-colors ${
              activeTab === "matrix" ? "bg-[#262626] text-white font-semibold" : "text-[#A3A3A3] hover:text-white"
            }`}
          >
            <Grid className="w-3.5 h-3.5" />
            <span>Host Matrix</span>
          </button>
        </div>
      </div>

      {/* Tab 1: 3D Cyber Range */}
      {activeTab === "3d" && (
        <Network3DVisualizer
          attackActive={scenarioStatus === "RUNNING" || eventsGenerated > 0}
          selectedHostId={selectedHostId}
          onSelectHost={(id) => setSelectedHostId(id)}
        />
      )}

      {/* Tab 2: 2D Attack Graph */}
      {activeTab === "2d" && (
        <AttackGraph2D nodes={graphData.nodes} edges={graphData.edges} />
      )}

      {/* Tab 3: Host Matrix */}
      {activeTab === "matrix" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {hosts.map((host) => (
            <div key={host.hostname} className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-3">
              <div className="flex justify-between items-center border-b border-[rgba(255,255,255,0.05)] pb-2">
                <div className="flex items-center gap-2">
                  {host.type === "gateway" ? (
                    <Shield className="w-4 h-4 text-amber-400" />
                  ) : host.type === "workstation" ? (
                    <Monitor className="w-4 h-4 text-blue-400" />
                  ) : (
                    <Server className="w-4 h-4 text-emerald-400" />
                  )}
                  <h3 className="font-semibold text-white text-sm font-mono">{host.hostname}</h3>
                </div>
                <span className="text-[10px] font-mono text-[#A3A3A3] bg-black px-2 py-0.5 rounded border border-[rgba(255,255,255,0.10)]">
                  {host.ip}
                </span>
              </div>

              <div className="space-y-1 text-xs text-[#A3A3A3]">
                <p><span className="text-white font-medium">Role:</span> {host.role}</p>
                <p><span className="text-white font-medium">OS:</span> {host.os}</p>
                <p><span className="text-white font-medium">Subnet:</span> {host.subnet}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

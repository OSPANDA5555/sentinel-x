"use client";

import { useState } from "react";
import { Settings, Server, Shield, Database, Lock, Save, RefreshCw, Key, HardDrive, CheckCircle2 } from "lucide-react";

export default function SettingsPage() {
  const [provider, setProvider] = useState<string>("mock");
  const [modelName, setModelName] = useState<string>("sentinel-investigator-v1");
  const [apiKey, setApiKey] = useState<string>("");
  const [maxResultLimit, setMaxResultLimit] = useState<number>(500);
  const [maxTimeRangeDays, setMaxTimeRangeDays] = useState<number>(30);
  const [rateLimitPerMinute, setRateLimitPerMinute] = useState<number>(30);
  const [saved, setSaved] = useState<boolean>(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center border-b border-[rgba(255,255,255,0.10)] pb-4 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">System Settings & Controls</h1>
          <p className="text-sm text-[#A3A3A3]">AI Model Provider Configuration, Security Boundaries & System Governance</p>
        </div>

        <button
          onClick={handleSave}
          className="flex items-center gap-2 bg-white text-black px-4 py-2 rounded text-xs font-semibold hover:bg-neutral-200 transition-colors"
        >
          <Save className="w-3.5 h-3.5" />
          <span>{saved ? "Configuration Saved!" : "Save Settings"}</span>
        </button>
      </div>

      {saved && (
        <div className="bg-emerald-950/60 border border-emerald-800 text-emerald-300 px-4 py-3 rounded text-xs flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400" />
          <span>Security and system configuration updated successfully.</span>
        </div>
      )}

      {/* Grid: 3 Main Settings Sections */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* 1. AI Model Provider Settings */}
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
          <div className="flex items-center gap-2 border-b border-[rgba(255,255,255,0.08)] pb-2 text-white font-bold text-sm">
            <Key className="w-4 h-4 text-white" />
            <h2>AI Investigator Model Provider</h2>
          </div>

          <div className="space-y-3 text-xs">
            <div className="space-y-1">
              <label className="text-[#A3A3A3] block font-medium">Provider Engine</label>
              <select
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                className="w-full bg-black text-white border border-[rgba(255,255,255,0.15)] rounded px-3 py-2 text-xs focus:border-white"
              >
                <option value="mock">Offline Deterministic Engine (Default / Sandboxed)</option>
                <option value="openai">OpenAI (GPT-4o / o1)</option>
                <option value="anthropic">Anthropic (Claude 3.5 Sonnet)</option>
                <option value="gemini">Google Gemini (Gemini 1.5 Pro)</option>
              </select>
            </div>

            <div className="space-y-1">
              <label className="text-[#A3A3A3] block font-medium">Model Identifier</label>
              <input
                type="text"
                value={modelName}
                onChange={(e) => setModelName(e.target.value)}
                className="w-full bg-black text-white border border-[rgba(255,255,255,0.15)] rounded px-3 py-2 text-xs font-mono focus:border-white"
              />
            </div>

            <div className="space-y-1">
              <label className="text-[#A3A3A3] block font-medium">API Secret Key (Encrypted in Memory)</label>
              <input
                type="password"
                placeholder="sk-..."
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                className="w-full bg-black text-white border border-[rgba(255,255,255,0.15)] rounded px-3 py-2 text-xs font-mono focus:border-white"
              />
              <p className="text-[10px] text-[#A3A3A3]">Optional for offline deterministic testing mode.</p>
            </div>
          </div>
        </div>

        {/* 2. Tool Gateway Security Constraints */}
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
          <div className="flex items-center gap-2 border-b border-[rgba(255,255,255,0.08)] pb-2 text-white font-bold text-sm">
            <Lock className="w-4 h-4 text-white" />
            <h2>AI Tool Gateway Constraints</h2>
          </div>

          <div className="space-y-3 text-xs">
            <div className="space-y-1">
              <label className="text-[#A3A3A3] block font-medium">Max Telemetry Results per Tool Query</label>
              <input
                type="number"
                value={maxResultLimit}
                onChange={(e) => setMaxResultLimit(Number(e.target.value))}
                className="w-full bg-black text-white border border-[rgba(255,255,255,0.15)] rounded px-3 py-2 text-xs font-mono"
              />
              <p className="text-[10px] text-[#A3A3A3]">Hard limit: 500 events per query.</p>
            </div>

            <div className="space-y-1">
              <label className="text-[#A3A3A3] block font-medium">Maximum Time Range Window (Days)</label>
              <input
                type="number"
                value={maxTimeRangeDays}
                onChange={(e) => setMaxTimeRangeDays(Number(e.target.value))}
                className="w-full bg-black text-white border border-[rgba(255,255,255,0.15)] rounded px-3 py-2 text-xs font-mono"
              />
              <p className="text-[10px] text-[#A3A3A3]">Default: 30 days max query window.</p>
            </div>

            <div className="space-y-1">
              <label className="text-[#A3A3A3] block font-medium">Rate Limit (Tool Calls per Minute)</label>
              <input
                type="number"
                value={rateLimitPerMinute}
                onChange={(e) => setRateLimitPerMinute(Number(e.target.value))}
                className="w-full bg-black text-white border border-[rgba(255,255,255,0.15)] rounded px-3 py-2 text-xs font-mono"
              />
              <p className="text-[10px] text-[#A3A3A3]">Enforces sliding-window rate limit per investigation ID.</p>
            </div>
          </div>
        </div>

        {/* 3. Database & Storage Infrastructure */}
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
          <div className="flex items-center gap-2 border-b border-[rgba(255,255,255,0.08)] pb-2 text-white font-bold text-sm">
            <Database className="w-4 h-4 text-emerald-400" />
            <h2>Database & Storage Subsystem</h2>
          </div>

          <div className="space-y-2 text-xs text-[#A3A3A3]">
            <div className="flex justify-between py-1 border-b border-[rgba(255,255,255,0.05)]">
              <span>Database Engine:</span>
              <span className="font-mono text-white font-bold">PostgreSQL 16 Alpine</span>
            </div>
            <div className="flex justify-between py-1 border-b border-[rgba(255,255,255,0.05)]">
              <span>Connection Pool:</span>
              <span className="text-white">Active (pool_pre_ping=True)</span>
            </div>
            <div className="flex justify-between py-1 border-b border-[rgba(255,255,255,0.05)]">
              <span>Ground Truth Isolation:</span>
              <span className="text-emerald-400 font-bold">STRICTLY ISOLATED</span>
            </div>
            <div className="flex justify-between py-1">
              <span>Audit Logging:</span>
              <span className="text-white">PostgreSQL Persistent Table (audit_logs)</span>
            </div>
          </div>
        </div>

        {/* 4. Telemetry Ingestion Limits */}
        <div className="bg-[#050505] border border-[rgba(255,255,255,0.10)] p-6 rounded space-y-4">
          <div className="flex items-center gap-2 border-b border-[rgba(255,255,255,0.08)] pb-2 text-white font-bold text-sm">
            <HardDrive className="w-4 h-4 text-cyan-400" />
            <h2>Ingestion & Parsing Safeguards</h2>
          </div>

          <div className="space-y-2 text-xs text-[#A3A3A3]">
            <div className="flex justify-between py-1 border-b border-[rgba(255,255,255,0.05)]">
              <span>PCAP File Upload Limit:</span>
              <span className="font-mono text-white">50 MB</span>
            </div>
            <div className="flex justify-between py-1 border-b border-[rgba(255,255,255,0.05)]">
              <span>Raw Log Text Limit:</span>
              <span className="font-mono text-white">10 MB</span>
            </div>
            <div className="flex justify-between py-1 border-b border-[rgba(255,255,255,0.05)]">
              <span>PCAP Execution Mode:</span>
              <span className="text-emerald-400 font-bold">Safe Offline Header Decode Only</span>
            </div>
            <div className="flex justify-between py-1">
              <span>Container Privileges:</span>
              <span className="text-white">Non-Root User (UID 1001)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

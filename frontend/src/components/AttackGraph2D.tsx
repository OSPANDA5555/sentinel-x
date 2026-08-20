"use client";

import { useState } from "react";
import { Server, User, Terminal, Globe, Cpu, Activity, ShieldAlert, Layers, ExternalLink, X } from "lucide-react";

interface NodeData {
  node_id: string;
  label: string;
  type: string;
  properties: any;
}

interface EdgeData {
  edge_id: string;
  source_node_id: string;
  target_node_id: string;
  relationship: string;
  evidence_ids: string[];
  description?: string;
}

interface AttackGraph2DProps {
  nodes: NodeData[];
  edges: EdgeData[];
}

export default function AttackGraph2D({ nodes = [], edges = [] }: AttackGraph2DProps) {
  const [selectedNode, setSelectedNode] = useState<NodeData | null>(null);
  const [selectedEdge, setSelectedEdge] = useState<EdgeData | null>(null);

  const getNodeIcon = (type: string) => {
    switch (type.toUpperCase()) {
      case "HOST": return <Server className="w-4 h-4 text-emerald-400" />;
      case "USER": return <User className="w-4 h-4 text-violet-400" />;
      case "PROCESS": return <Terminal className="w-4 h-4 text-amber-400" />;
      case "DOMAIN": return <Globe className="w-4 h-4 text-cyan-400" />;
      case "IP": return <Activity className="w-4 h-4 text-rose-400" />;
      case "SERVICE": return <Cpu className="w-4 h-4 text-pink-400" />;
      default: return <Layers className="w-4 h-4 text-neutral-400" />;
    }
  };

  const getNodeBadgeClass = (type: string) => {
    switch (type.toUpperCase()) {
      case "HOST": return "border-emerald-500/30 bg-emerald-950/20 text-emerald-300";
      case "USER": return "border-violet-500/30 bg-violet-950/20 text-violet-300";
      case "PROCESS": return "border-amber-500/30 bg-amber-950/20 text-amber-300";
      case "DOMAIN": return "border-cyan-500/30 bg-cyan-950/20 text-cyan-300";
      case "IP": return "border-rose-500/30 bg-rose-950/20 text-rose-300";
      case "SERVICE": return "border-pink-500/30 bg-pink-950/20 text-pink-300";
      default: return "border-white/20 bg-black text-white";
    }
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Nodes Column */}
        <div className="lg:col-span-2 bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-3">
          <div className="flex justify-between items-center border-b border-[rgba(255,255,255,0.10)] pb-2">
            <h3 className="text-sm font-bold text-white">Reconstructed Attack Entities ({nodes.length})</h3>
            <span className="text-xs text-[#A3A3A3]">Click entity or relationship to inspect</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 max-h-[420px] overflow-y-auto pr-1">
            {nodes.map((node) => (
              <div
                key={node.node_id}
                onClick={() => { setSelectedNode(node); setSelectedEdge(null); }}
                className={`p-3 rounded border cursor-pointer transition-all flex items-start justify-between ${
                  selectedNode?.node_id === node.node_id
                    ? "border-white bg-[#171717]"
                    : "border-[rgba(255,255,255,0.08)] bg-black hover:border-[rgba(255,255,255,0.30)]"
                }`}
              >
                <div className="flex items-center gap-2.5">
                  <div className="p-1.5 rounded bg-[#111111] border border-[rgba(255,255,255,0.10)]">
                    {getNodeIcon(node.type)}
                  </div>
                  <div>
                    <span className="text-xs font-semibold text-white block truncate max-w-[160px]">{node.label}</span>
                    <span className="text-[10px] text-[#A3A3A3] font-mono">{node.type}</span>
                  </div>
                </div>
                <span className={`text-[9px] font-mono font-bold px-2 py-0.5 rounded border ${getNodeBadgeClass(node.type)}`}>
                  {node.type}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Relationship Edges & Evidence Drawer */}
        <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-4 rounded space-y-3 flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-bold text-white border-b border-[rgba(255,255,255,0.10)] pb-2 mb-3">
              Correlated Attack Edges ({edges.length})
            </h3>
            <div className="space-y-2 max-h-[220px] overflow-y-auto pr-1">
              {edges.map((edge) => (
                <div
                  key={edge.edge_id}
                  onClick={() => { setSelectedEdge(edge); setSelectedNode(null); }}
                  className={`p-2.5 rounded border cursor-pointer text-xs space-y-1 ${
                    selectedEdge?.edge_id === edge.edge_id
                      ? "border-white bg-[#171717]"
                      : "border-[rgba(255,255,255,0.08)] bg-black hover:border-[rgba(255,255,255,0.25)]"
                  }`}
                >
                  <div className="flex justify-between items-center text-[11px]">
                    <span className="font-mono font-bold text-rose-400">{edge.relationship}</span>
                    <span className="text-[10px] text-[#A3A3A3]">{edge.evidence_ids.length} Evidence IDs</span>
                  </div>
                  <p className="text-[11px] text-[#A3A3A3] truncate">{edge.description || "Correlated graph relationship."}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Inspection Drawer */}
          {(selectedNode || selectedEdge) && (
            <div className="bg-black border border-[rgba(255,255,255,0.15)] p-3 rounded space-y-2 mt-3">
              <div className="flex justify-between items-center text-xs border-b border-[rgba(255,255,255,0.08)] pb-1.5">
                <span className="font-bold text-white">
                  {selectedNode ? `Entity: ${selectedNode.label}` : `Relationship: ${selectedEdge?.relationship}`}
                </span>
                <button onClick={() => { setSelectedNode(null); setSelectedEdge(null); }} className="text-[#A3A3A3] hover:text-white">
                  <X className="w-3.5 h-3.5" />
                </button>
              </div>

              {selectedNode && (
                <div className="text-xs space-y-1 font-mono text-[#A3A3A3]">
                  <div>Type: <span className="text-white">{selectedNode.type}</span></div>
                  <div>Node ID: <span className="text-white">{selectedNode.node_id}</span></div>
                  <pre className="text-[10px] text-white/80 bg-[#111] p-1.5 rounded overflow-x-auto">
                    {JSON.stringify(selectedNode.properties, null, 2)}
                  </pre>
                </div>
              )}

              {selectedEdge && (
                <div className="text-xs space-y-1 text-[#A3A3A3]">
                  <div>Description: <span className="text-white">{selectedEdge.description}</span></div>
                  <div>Evidence IDs: <code className="text-emerald-400">{selectedEdge.evidence_ids.join(", ") || "None"}</code></div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

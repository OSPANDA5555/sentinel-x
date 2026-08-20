"use client";

import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { Shield, Server, Laptop, Database, Globe, Key, Activity, Eye, Layers, AlertTriangle, X } from "lucide-react";

interface HostNodeData {
  id: string;
  name: string;
  role: string;
  ip: string;
  zone: string;
  position: [number, number, number];
  color: number;
  status: "NORMAL" | "ALERT" | "COMPROMISED";
  details: string;
}

interface Network3DProps {
  attackActive?: boolean;
  selectedHostId?: string | null;
  onSelectHost?: (hostId: string) => void;
}

const HOSTS: HostNodeData[] = [
  { id: "internet", name: "External Internet", role: "Attacker Vector", ip: "203.0.113.10", zone: "WAN", position: [-8, 4, 0], color: 0xef4444, status: "ALERT", details: "Adversary infrastructure generating unauthorized web probes." },
  { id: "firewall", name: "Border Firewall", role: "Perimeter Defense", ip: "10.0.0.1", zone: "Perimeter", position: [-4, 2, 0], color: 0x3b82f6, status: "NORMAL", details: "Stateful packet filter routing WAN to DMZ." },
  { id: "web-server-01", name: "web-server-01", role: "Public Web Server (DMZ)", ip: "10.0.1.10", zone: "DMZ (10.0.1.0/24)", position: [-1, 0, 2], color: 0x10b981, status: "COMPROMISED", details: "Target of Initial Access exploit via POST /upload.php." },
  { id: "auth-server-01", name: "auth-server-01", role: "Domain Auth Controller", ip: "10.0.1.20", zone: "Core (10.0.1.0/24)", position: [3, 2, 2], color: 0x8b5cf6, status: "COMPROMISED", details: "Kerberos/SSH auth server targeted during Lateral Movement." },
  { id: "db-server-01", name: "db-server-01", role: "Enterprise Database", ip: "10.0.1.30", zone: "Core (10.0.1.0/24)", position: [3, -2, 2], color: 0xec4899, status: "NORMAL", details: "PostgreSQL database containing corporate records." },
  { id: "workstation-01", name: "workstation-01", role: "Corporate Workstation", ip: "10.0.2.50", zone: "User Subnet (10.0.2.0/24)", position: [6, 3, -2], color: 0x06b6d4, status: "NORMAL", details: "Workstation for user j.doe." },
  { id: "workstation-02", name: "workstation-02", role: "Corporate Workstation", ip: "10.0.2.51", zone: "User Subnet (10.0.2.0/24)", position: [6, -1, -2], color: 0x06b6d4, status: "NORMAL", details: "Workstation for user a.smith." },
  { id: "jump-host-01", name: "jump-host-01", role: "SSH Bastion Jump Host", ip: "10.0.2.100", zone: "Management (10.0.2.0/24)", position: [2, 0, -3], color: 0xf59e0b, status: "NORMAL", details: "Secure administrative bastion." },
  { id: "siem-server", name: "siem-server", role: "SOC SIEM & Collector", ip: "10.0.1.50", zone: "Core (10.0.1.0/24)", position: [0, -3, 0], color: 0x10b981, status: "NORMAL", details: "Centralized telemetry ingestion and event store." }
];

const CONNECTIONS: [string, string][] = [
  ["internet", "firewall"],
  ["firewall", "web-server-01"],
  ["web-server-01", "auth-server-01"],
  ["web-server-01", "siem-server"],
  ["auth-server-01", "db-server-01"],
  ["auth-server-01", "jump-host-01"],
  ["jump-host-01", "workstation-01"],
  ["jump-host-01", "workstation-02"],
  ["workstation-01", "siem-server"],
  ["workstation-02", "siem-server"]
];

const ATTACK_PATHS: [string, string][] = [
  ["internet", "web-server-01"],
  ["web-server-01", "auth-server-01"],
  ["auth-server-01", "jump-host-01"]
];

export default function Network3DVisualizer({ attackActive = true, selectedHostId, onSelectHost }: Network3DProps) {
  const mountRef = useRef<HTMLDivElement>(null);
  const [selectedHost, setSelectedHost] = useState<HostNodeData | null>(null);
  const [webglSupported, setWebglSupported] = useState<boolean>(true);
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);

  useEffect(() => {
    if (selectedHostId) {
      const match = HOSTS.find(h => h.id === selectedHostId);
      if (match) setSelectedHost(match);
    }
  }, [selectedHostId]);

  useEffect(() => {
    if (!mountRef.current) return;

    // Check WebGL availability
    try {
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl") || canvas.getContext("experimental-webgl");
      if (!gl) {
        setWebglSupported(false);
        return;
      }
    } catch {
      setWebglSupported(false);
      return;
    }

    const container = mountRef.current;
    const width = container.clientWidth || 800;
    const height = container.clientHeight || 500;

    // 1. Scene & Camera
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x050505, 0.03);

    const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 1000);
    camera.position.set(0, 8, 16);
    camera.lookAt(0, 0, 0);

    // 2. Renderer
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.replaceChildren(renderer.domElement);

    // 3. Grid & Lighting
    const grid = new THREE.GridHelper(24, 24, 0x262626, 0x141414);
    grid.position.y = -4;
    scene.add(grid);

    const ambientLight = new THREE.AmbientLight(0xffffff, 0.8);
    scene.add(ambientLight);

    const pointLight = new THREE.PointLight(0xffffff, 2, 50);
    pointLight.position.set(0, 10, 10);
    scene.add(pointLight);

    // 4. Node Meshes
    const nodeMeshes: { [id: string]: THREE.Mesh } = {};
    const raycastTargets: THREE.Object3D[] = [];

    HOSTS.forEach((host) => {
      const isCompromised = attackActive && (host.id === "web-server-01" || host.id === "auth-server-01");
      const geom = new THREE.SphereGeometry(isCompromised ? 0.65 : 0.5, 32, 32);
      const colorHex = isCompromised ? 0xef4444 : host.color;
      const mat = new THREE.MeshStandardMaterial({
        color: colorHex,
        emissive: isCompromised ? 0x991b1b : 0x111111,
        emissiveIntensity: isCompromised ? 0.8 : 0.2,
        roughness: 0.3,
        metalness: 0.7,
      });

      const mesh = new THREE.Mesh(geom, mat);
      mesh.position.set(...host.position);
      mesh.userData = { hostId: host.id, hostData: host };
      scene.add(mesh);
      nodeMeshes[host.id] = mesh;
      raycastTargets.push(mesh);

      // Add Orbit Wireframe Ring
      const ringGeom = new THREE.RingGeometry(0.8, 0.85, 32);
      const ringMat = new THREE.MeshBasicMaterial({
        color: isCompromised ? 0xef4444 : 0x404040,
        side: THREE.DoubleSide,
        transparent: true,
        opacity: 0.5
      });
      const ring = new THREE.Mesh(ringGeom, ringMat);
      ring.rotation.x = Math.PI / 2;
      ring.position.set(...host.position);
      scene.add(ring);
    });

    // 5. Connection Lines
    const lineMat = new THREE.LineBasicMaterial({ color: 0x333333, transparent: true, opacity: 0.6 });
    CONNECTIONS.forEach(([srcId, dstId]) => {
      const src = nodeMeshes[srcId];
      const dst = nodeMeshes[dstId];
      if (src && dst) {
        const points = [src.position, dst.position];
        const geom = new THREE.BufferGeometry().setFromPoints(points);
        const line = new THREE.Line(geom, lineMat);
        scene.add(line);
      }
    });

    // 6. Animated Attack Path Lines (Red Glowing Dashes)
    const attackLineMat = new THREE.LineDashedMaterial({
      color: 0xff3333,
      dashSize: 0.4,
      gapSize: 0.2,
      linewidth: 2,
    });

    const attackLines: THREE.Line[] = [];
    if (attackActive) {
      ATTACK_PATHS.forEach(([srcId, dstId]) => {
        const src = nodeMeshes[srcId];
        const dst = nodeMeshes[dstId];
        if (src && dst) {
          const points = [src.position, dst.position];
          const geom = new THREE.BufferGeometry().setFromPoints(points);
          const line = new THREE.Line(geom, attackLineMat);
          line.computeLineDistances();
          scene.add(line);
          attackLines.push(line);
        }
      });
    }

    // 7. Raycasting for Hover & Click
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    const onPointerMove = (e: MouseEvent) => {
      const rect = container.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      raycaster.setFromCamera(mouse, camera);
      const intersects = raycaster.intersectObjects(raycastTargets);
      if (intersects.length > 0) {
        const target = intersects[0].object;
        setHoveredNode(target.userData.hostData?.name || null);
        container.style.cursor = "pointer";
      } else {
        setHoveredNode(null);
        container.style.cursor = "grab";
      }
    };

    const onPointerDown = (e: MouseEvent) => {
      const rect = container.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      raycaster.setFromCamera(mouse, camera);
      const intersects = raycaster.intersectObjects(raycastTargets);
      if (intersects.length > 0) {
        const host = intersects[0].object.userData.hostData as HostNodeData;
        setSelectedHost(host);
        if (onSelectHost) onSelectHost(host.id);
      }
    };

    container.addEventListener("mousemove", onPointerMove);
    container.addEventListener("click", onPointerDown);

    // 8. Orbit Animation Loop
    let angle = 0;
    let animId: number;

    const animate = () => {
      animId = requestAnimationFrame(animate);
      angle += 0.002;

      // Gentle camera sway
      camera.position.x = Math.sin(angle) * 16;
      camera.position.z = Math.cos(angle) * 16;
      camera.lookAt(0, 0, 0);

      // Pulse compromised node scales
      if (attackActive) {
        const scalePulse = 1 + Math.sin(Date.now() * 0.006) * 0.12;
        if (nodeMeshes["web-server-01"]) nodeMeshes["web-server-01"].scale.set(scalePulse, scalePulse, scalePulse);
        if (nodeMeshes["auth-server-01"]) nodeMeshes["auth-server-01"].scale.set(scalePulse, scalePulse, scalePulse);
      }

      renderer.render(scene, camera);
    };
    animate();

    // Resize handler
    const onResize = () => {
      if (!container) return;
      const w = container.clientWidth;
      const h = container.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener("resize", onResize);

    return () => {
      cancelAnimationFrame(animId);
      container.removeEventListener("mousemove", onPointerMove);
      container.removeEventListener("click", onPointerDown);
      window.removeEventListener("resize", onResize);
      renderer.dispose();
    };
  }, [attackActive, onSelectHost]);

  // Non-WebGL Fallback View
  if (!webglSupported) {
    return (
      <div className="bg-[#0A0A0A] border border-[rgba(255,255,255,0.10)] p-6 rounded text-center space-y-4">
        <AlertTriangle className="w-8 h-8 text-amber-400 mx-auto" />
        <h3 className="text-lg font-bold text-white">2D Topology Fallback Mode</h3>
        <p className="text-xs text-[#A3A3A3]">WebGL context not available. Displaying structured 2D Cyber Range topology.</p>
        <div className="grid grid-cols-3 gap-3">
          {HOSTS.map((h) => (
            <div key={h.id} onClick={() => setSelectedHost(h)} className="p-3 bg-black border border-[rgba(255,255,255,0.10)] rounded text-left cursor-pointer hover:border-white">
              <span className="text-xs font-bold text-white block">{h.name}</span>
              <span className="text-[10px] font-mono text-[#A3A3A3]">{h.ip}</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="relative w-full h-[520px] bg-black border border-[rgba(255,255,255,0.10)] rounded overflow-hidden">
      {/* 3D Canvas Mount */}
      <div ref={mountRef} className="w-full h-full" />

      {/* Top Overlay HUD */}
      <div className="absolute top-4 left-4 pointer-events-none flex items-center gap-3">
        <div className="bg-[#0A0A0A]/90 border border-[rgba(255,255,255,0.15)] px-3 py-1.5 rounded backdrop-blur text-xs flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span className="font-mono text-white font-semibold">3D CYBER RANGE: ONLINE</span>
        </div>
        {attackActive && (
          <div className="bg-rose-950/80 border border-rose-800 px-3 py-1.5 rounded backdrop-blur text-xs text-rose-300 font-bold flex items-center gap-1.5">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>ACTIVE ADVERSARIAL TRAJECTORY DETECTED</span>
          </div>
        )}
      </div>

      {/* Hover Tooltip */}
      {hoveredNode && (
        <div className="absolute bottom-4 left-4 bg-black/90 border border-white/30 px-3 py-1 rounded text-xs font-mono text-white">
          Inspect: {hoveredNode}
        </div>
      )}

      {/* Selected Node Details Drawer */}
      {selectedHost && (
        <div className="absolute top-4 right-4 w-80 bg-[#0A0A0A]/95 border border-[rgba(255,255,255,0.20)] p-4 rounded backdrop-blur space-y-3 shadow-2xl z-20">
          <div className="flex justify-between items-start border-b border-[rgba(255,255,255,0.10)] pb-2">
            <div>
              <h3 className="text-sm font-bold text-white font-mono">{selectedHost.name}</h3>
              <p className="text-xs text-[#A3A3A3]">{selectedHost.role}</p>
            </div>
            <button onClick={() => setSelectedHost(null)} className="text-[#A3A3A3] hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="space-y-1.5 text-xs text-[#A3A3A3]">
            <div className="flex justify-between">
              <span>IP Address:</span>
              <span className="font-mono text-white">{selectedHost.ip}</span>
            </div>
            <div className="flex justify-between">
              <span>Network Zone:</span>
              <span className="text-white">{selectedHost.zone}</span>
            </div>
            <div className="flex justify-between">
              <span>Threat Status:</span>
              <span className={selectedHost.status === "COMPROMISED" ? "text-rose-400 font-bold" : "text-emerald-400 font-bold"}>
                {selectedHost.status}
              </span>
            </div>
          </div>

          <div className="text-xs bg-black p-2.5 rounded border border-[rgba(255,255,255,0.08)] text-[#A3A3A3]">
            {selectedHost.details}
          </div>
        </div>
      )}
    </div>
  );
}

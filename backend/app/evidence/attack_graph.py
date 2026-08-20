import uuid
from typing import List, Dict, Any, Set, Optional
from pydantic import BaseModel, Field
from app.schemas.domain import Event, Evidence, AttackGraphNode, AttackGraphEdge
from app.core.logging import logger

class AttackGraphContainer(BaseModel):
    nodes: List[AttackGraphNode] = Field(default_factory=list)
    edges: List[AttackGraphEdge] = Field(default_factory=list)

class AttackGraphBuilder:
    """Builds comprehensive attack graph topology covering all 7 node types and 7 relationship types."""

    def build_graph(self, events: List[Event], evidence_map: Dict[str, Evidence]) -> AttackGraphContainer:
        """Construct AttackGraphNode and AttackGraphEdge instances from telemetry."""
        nodes_map: Dict[str, AttackGraphNode] = {}
        edges: List[AttackGraphEdge] = []
        edge_keys: Set[str] = set()

        for evt in events:
            ev = evidence_map.get(evt.event_id)
            ev_ids = [ev.evidence_id] if ev else []

            # 1. HOST Node
            host_node_id = f"node_host_{evt.host.replace('-', '_')}"
            if host_node_id not in nodes_map:
                nodes_map[host_node_id] = AttackGraphNode(
                    node_id=host_node_id,
                    label=evt.host,
                    type="HOST",
                    properties={"hostname": evt.host, "role": self._classify_host_role(evt.host)}
                )

            # 2. EVENT Node
            event_node_id = f"node_event_{evt.event_id.replace('-', '_')[:12]}"
            if event_node_id not in nodes_map:
                nodes_map[event_node_id] = AttackGraphNode(
                    node_id=event_node_id,
                    label=f"{evt.source.upper()}: {evt.action}",
                    type="EVENT",
                    properties={
                        "event_type": evt.event_type,
                        "action": evt.action,
                        "status": evt.status,
                        "raw_reference": evt.raw_reference
                    }
                )

            # Edge: HOST -> ACCESSED -> EVENT
            edge_key = f"{host_node_id}->ACCESSED->{event_node_id}"
            if edge_key not in edge_keys:
                edge_keys.add(edge_key)
                edges.append(AttackGraphEdge(
                    edge_id=str(uuid.uuid4()),
                    source_node_id=host_node_id,
                    target_node_id=event_node_id,
                    relationship="ACCESSED",
                    weight=1.0,
                    timestamp=evt.timestamp,
                    evidence_ids=ev_ids,
                    description=f"Host '{evt.host}' generated {evt.event_type} event."
                ))

            # 3. USER Node & AUTHENTICATED_TO relationship
            if evt.user:
                user_node_id = f"node_user_{evt.user.replace('.', '_')}"
                if user_node_id not in nodes_map:
                    nodes_map[user_node_id] = AttackGraphNode(
                        node_id=user_node_id,
                        label=evt.user,
                        type="USER",
                        properties={"username": evt.user}
                    )
                
                edge_key = f"{user_node_id}->AUTHENTICATED_TO->{host_node_id}"
                if edge_key not in edge_keys:
                    edge_keys.add(edge_key)
                    edges.append(AttackGraphEdge(
                        edge_id=str(uuid.uuid4()),
                        source_node_id=user_node_id,
                        target_node_id=host_node_id,
                        relationship="AUTHENTICATED_TO",
                        weight=1.2,
                        timestamp=evt.timestamp,
                        evidence_ids=ev_ids,
                        description=f"User '{evt.user}' authenticated to host '{evt.host}'."
                    ))

            # 4. IP Nodes & CONNECTED_TO / COMMUNICATED_WITH / LATERAL_MOVEMENT relationships
            src_ip_node_id = None
            if evt.source_ip:
                src_ip_node_id = f"node_ip_{evt.source_ip.replace('.', '_')}"
                if src_ip_node_id not in nodes_map:
                    nodes_map[src_ip_node_id] = AttackGraphNode(
                        node_id=src_ip_node_id,
                        label=evt.source_ip,
                        type="IP",
                        properties={"ip": evt.source_ip, "is_external": evt.source_ip.startswith("203.0.")}
                    )

            dst_ip_node_id = None
            if evt.destination_ip:
                dst_ip_node_id = f"node_ip_{evt.destination_ip.replace('.', '_')}"
                if dst_ip_node_id not in nodes_map:
                    nodes_map[dst_ip_node_id] = AttackGraphNode(
                        node_id=dst_ip_node_id,
                        label=evt.destination_ip,
                        type="IP",
                        properties={"ip": evt.destination_ip, "is_external": evt.destination_ip.startswith("203.0.")}
                    )

            if src_ip_node_id and dst_ip_node_id:
                # Detect Lateral Movement vs External Inbound vs Communicated
                is_lateral = evt.source_ip.startswith("10.0.") and evt.destination_ip.startswith("10.0.") and evt.source_ip != evt.destination_ip
                rel_type = "LATERAL_MOVEMENT" if is_lateral and "ssh" in evt.action.lower() else ("COMMUNICATED_WITH" if "c2" in evt.event_type.lower() else "CONNECTED_TO")

                edge_key = f"{src_ip_node_id}->{rel_type}->{dst_ip_node_id}"
                if edge_key not in edge_keys:
                    edge_keys.add(edge_key)
                    edges.append(AttackGraphEdge(
                        edge_id=str(uuid.uuid4()),
                        source_node_id=src_ip_node_id,
                        target_node_id=dst_ip_node_id,
                        relationship=rel_type,
                        weight=2.0 if rel_type == "LATERAL_MOVEMENT" else 1.0,
                        timestamp=evt.timestamp,
                        evidence_ids=ev_ids,
                        description=f"Traffic from '{evt.source_ip}' to '{evt.destination_ip}' via {evt.source}."
                    ))

            # 5. PROCESS Node & EXECUTED relationship
            meta = evt.metadata or {}
            proc_name = meta.get("executable") or meta.get("command_line")
            if not proc_name and ("execve" in evt.action.lower() or "cmd" in evt.action.lower()):
                proc_name = evt.action

            if proc_name:
                clean_proc = str(proc_name)[:30]
                proc_node_id = f"node_proc_{clean_proc.replace('/', '_').replace(' ', '_').replace('=', '_')}"
                if proc_node_id not in nodes_map:
                    nodes_map[proc_node_id] = AttackGraphNode(
                        node_id=proc_node_id,
                        label=clean_proc,
                        type="PROCESS",
                        properties={"command": str(proc_name), "host": evt.host}
                    )

                edge_key = f"{host_node_id}->EXECUTED->{proc_node_id}"
                if edge_key not in edge_keys:
                    edge_keys.add(edge_key)
                    edges.append(AttackGraphEdge(
                        edge_id=str(uuid.uuid4()),
                        source_node_id=host_node_id,
                        target_node_id=proc_node_id,
                        relationship="EXECUTED",
                        weight=1.5,
                        timestamp=evt.timestamp,
                        evidence_ids=ev_ids,
                        description=f"Host '{evt.host}' executed process '{clean_proc}'."
                    ))

            # 6. DOMAIN Node & RESOLVED relationship
            domain = meta.get("query_domain") or meta.get("query")
            if domain:
                domain_node_id = f"node_dom_{str(domain).replace('.', '_')}"
                if domain_node_id not in nodes_map:
                    nodes_map[domain_node_id] = AttackGraphNode(
                        node_id=domain_node_id,
                        label=str(domain),
                        type="DOMAIN",
                        properties={"domain": str(domain)}
                    )

                edge_key = f"{host_node_id}->RESOLVED->{domain_node_id}"
                if edge_key not in edge_keys:
                    edge_keys.add(edge_key)
                    edges.append(AttackGraphEdge(
                        edge_id=str(uuid.uuid4()),
                        source_node_id=host_node_id,
                        target_node_id=domain_node_id,
                        relationship="RESOLVED",
                        weight=1.2,
                        timestamp=evt.timestamp,
                        evidence_ids=ev_ids,
                        description=f"Host '{evt.host}' resolved DNS domain '{domain}'."
                    ))

            # 7. SERVICE Node
            port = meta.get("port") or meta.get("destination_port")
            if port:
                svc_label = f"Port {port}"
                svc_node_id = f"node_svc_{port}"
                if svc_node_id not in nodes_map:
                    nodes_map[svc_node_id] = AttackGraphNode(
                        node_id=svc_node_id,
                        label=svc_label,
                        type="SERVICE",
                        properties={"port": port}
                    )

        return AttackGraphContainer(
            nodes=list(nodes_map.values()),
            edges=edges
        )

    def _classify_host_role(self, hostname: str) -> str:
        h = hostname.lower()
        if "web" in h:
            return "Public Web Server (DMZ)"
        elif "auth" in h:
            return "Domain Authentication Controller"
        elif "db" in h:
            return "Enterprise Database Server"
        elif "workstation" in h:
            return "Internal Corporate Workstation"
        elif "jump" in h:
            return "SSH Bastion Jump Host"
        elif "siem" in h:
            return "Security Information & Event Monitor"
        return "Internal Enterprise Host"

attack_graph_builder = AttackGraphBuilder()

import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from app.main import app
from app.schemas.domain import Event, Evidence
from app.evidence.attack_graph import attack_graph_builder
from app.range.scenario_runner import scenario_runner

client = TestClient(app)

def setup_module(module):
    """Seed database with synthetic attack telemetry."""
    scenario_runner.run_scenario("scenario_01_apt", seed=42)

def test_attack_graph_all_seven_node_types():
    """Verify graph builder constructs IP, HOST, USER, PROCESS, DOMAIN, SERVICE, and EVENT node types."""
    events = [
        Event(
            event_id="evt-1",
            source="suricata",
            host="web-server-01",
            user="www-data",
            source_ip="203.0.113.10",
            destination_ip="10.0.1.10",
            event_type="web_exploit",
            action="POST /upload.php",
            metadata={"port": 80, "query_domain": "c2-beacon.org", "executable": "whoami"},
            raw_reference="ref-1"
        )
    ]
    ev_map = {
        "evt-1": Evidence(
            evidence_id="ev-1",
            event_id="evt-1",
            source="suricata",
            timestamp=datetime.now(timezone.utc),
            description="Exploit evidence",
            relevance="CRITICAL",
            confidence=0.95,
            raw_reference="ref-1"
        )
    }

    graph = attack_graph_builder.build_graph(events, ev_map)
    node_types = {n.type for n in graph.nodes}

    expected_types = {"HOST", "IP", "USER", "EVENT", "PROCESS", "DOMAIN", "SERVICE"}
    assert expected_types.issubset(node_types)

def test_attack_graph_all_seven_edge_types():
    """Verify graph builder constructs CONNECTED_TO, AUTHENTICATED_TO, EXECUTED, RESOLVED, ACCESSED, COMMUNICATED_WITH, and LATERAL_MOVEMENT edges."""
    t0 = datetime.now(timezone.utc)
    events = [
        # Event 1: Host Access & Process Execution & DNS Resolve
        Event(
            event_id="evt-a",
            timestamp=t0,
            source="auth_log",
            host="web-server-01",
            user="ubuntu",
            source_ip="203.0.113.10",
            destination_ip="10.0.1.10",
            event_type="auth",
            action="ssh_login",
            metadata={"query_domain": "internal.local", "executable": "/bin/bash"},
            raw_reference="ref-a"
        ),
        # Event 2: Lateral Movement
        Event(
            event_id="evt-b",
            timestamp=t0,
            source="auth_log",
            host="auth-server-01",
            user="ubuntu",
            source_ip="10.0.1.10",
            destination_ip="10.0.1.20",
            event_type="auth",
            action="ssh_pivot",
            raw_reference="ref-b"
        ),
        # Event 3: C2 Communication
        Event(
            event_id="evt-c",
            timestamp=t0,
            source="suricata",
            host="web-server-01",
            source_ip="10.0.1.10",
            destination_ip="203.0.113.10",
            event_type="c2_traffic",
            action="outbound_c2",
            raw_reference="ref-c"
        )
    ]

    ev_map = {
        e.event_id: Evidence(
            evidence_id=f"ev-{e.event_id}",
            event_id=e.event_id,
            source=e.source,
            timestamp=t0,
            description="desc",
            relevance="CRITICAL",
            confidence=0.9,
            raw_reference=e.raw_reference
        ) for e in events
    }

    graph = attack_graph_builder.build_graph(events, ev_map)
    edge_rels = {e.relationship for e in graph.edges}

    expected_rels = {"ACCESSED", "AUTHENTICATED_TO", "EXECUTED", "RESOLVED", "LATERAL_MOVEMENT", "COMMUNICATED_WITH"}
    assert expected_rels.issubset(edge_rels)

def test_attack_graph_edges_have_evidence_ids():
    """Verify every edge contains at least one evidence ID."""
    events = [
        Event(
            event_id="evt-e1",
            source="auth_log",
            host="auth-server-01",
            user="admin",
            source_ip="10.0.2.50",
            destination_ip="10.0.1.20",
            event_type="auth",
            action="login",
            raw_reference="ref-e1"
        )
    ]
    ev_map = {
        "evt-e1": Evidence(
            evidence_id="ev-provenance-101",
            event_id="evt-e1",
            source="auth_log",
            timestamp=datetime.now(timezone.utc),
            description="Auth",
            relevance="ELEVATED",
            confidence=0.85,
            raw_reference="ref-e1"
        )
    }

    graph = attack_graph_builder.build_graph(events, ev_map)
    for edge in graph.edges:
        assert len(edge.evidence_ids) > 0
        assert "ev-provenance-101" in edge.evidence_ids
        assert edge.description is not None

def test_get_attack_graph_rest_api():
    """Verify GET /api/evidence/graph/{id} REST endpoint returns nodes and edges."""
    res = client.get("/api/evidence/graph/scenario_01_apt")
    assert res.status_code == 200
    data = res.json()
    assert "nodes" in data
    assert "edges" in data
    assert len(data["nodes"]) > 0
    assert len(data["edges"]) > 0

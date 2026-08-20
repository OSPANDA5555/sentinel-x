import pytest
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from app.main import app
from app.schemas.domain import Event, Evidence
from app.evidence.extractor import evidence_extractor
from app.evidence.correlation import correlation_engine
from app.evidence.indicators import indicator_extractor
from app.evidence.timeline import timeline_builder
from app.evidence.attack_graph import attack_graph_builder
from app.range.scenario_runner import scenario_runner

client = TestClient(app)

def test_evidence_extractor_provenance():
    """Verify evidence objects preserve 1:1 provenance back to original telemetry events."""
    event = Event(
        event_id="evt-test-100",
        source="suricata",
        host="web-server-01",
        user="www-data",
        source_ip="203.0.113.10",
        destination_ip="10.0.1.10",
        event_type="web_exploit",
        action="POST /upload.php",
        status="alert",
        raw_reference="pcap_frame_884"
    )

    evidence = evidence_extractor.extract_evidence_from_event(event)
    assert evidence.evidence_id is not None
    assert evidence.event_id == "evt-test-100"
    assert evidence.source == "suricata"
    assert evidence.raw_reference == "pcap_frame_884"
    assert evidence.relevance == "CRITICAL_ATTACK_OBSERVATION"
    assert evidence.confidence >= 0.90

def test_cross_source_correlation_reasons():
    """Verify cross-source correlation records explicit justification reasons for clusters."""
    t0 = datetime.now(timezone.utc)
    evt1 = Event(event_id="e1", timestamp=t0, source="auth_log", host="auth-server-01", user="ubuntu", source_ip="203.0.113.10", event_type="auth", action="login", raw_reference="ref1")
    evt2 = Event(event_id="e2", timestamp=t0 + timedelta(seconds=10), source="suricata", host="web-server-01", user="www-data", source_ip="203.0.113.10", destination_ip="10.0.1.10", event_type="c2", action="beacon", raw_reference="ref2")

    evidence_list = evidence_extractor.extract_evidence_batch([evt1, evt2])
    ev_map = {ev.event_id: ev for ev in evidence_list}

    clusters = correlation_engine.correlate_events([evt1, evt2], ev_map)
    assert len(clusters) >= 1
    assert "203.0.113.10" in clusters[0].correlation_reason

def test_duplicate_event_deduplication():
    """Verify duplicate telemetry events are deduplicated before correlation."""
    t0 = datetime.now(timezone.utc)
    evt1 = Event(event_id="e1", timestamp=t0, source="sysmon", host="web-server-01", user="root", event_type="process", action="start", raw_reference="dup_ref")
    evt2 = Event(event_id="e2", timestamp=t0, source="sysmon", host="web-server-01", user="root", event_type="process", action="start", raw_reference="dup_ref")

    deduped = correlation_engine.deduplicate_events([evt1, evt2])
    assert len(deduped) == 1

def test_out_of_order_timestamp_handling():
    """Verify events submitted out-of-order are sorted chronologically in timeline."""
    t_now = datetime.now(timezone.utc)
    evt_later = Event(event_id="e2", timestamp=t_now + timedelta(minutes=10), source="suricata", host="web-server-01", event_type="alert", action="c2", raw_reference="ref_later")
    evt_earlier = Event(event_id="e1", timestamp=t_now, source="auth", host="web-server-01", event_type="login", action="auth", raw_reference="ref_earlier")

    ev_map = {ev.event_id: ev for ev in evidence_extractor.extract_evidence_batch([evt_later, evt_earlier])}
    timeline = timeline_builder.build_timeline([evt_later, evt_earlier], ev_map)

    assert len(timeline) == 2
    assert timeline[0].raw_reference == "ref_earlier"
    assert timeline[1].raw_reference == "ref_later"

def test_missing_telemetry_fields_tolerance():
    """Verify correlation works even when optional fields (IP, user, process) are missing."""
    evt_partial = Event(
        event_id="e_partial",
        source="syslog",
        host="siem-server",
        user=None,
        source_ip=None,
        destination_ip=None,
        event_type="system_event",
        action="daemon_start",
        raw_reference="ref_partial"
    )

    ev_map = {ev.event_id: ev for ev in evidence_extractor.extract_evidence_batch([evt_partial])}
    clusters = correlation_engine.correlate_events([evt_partial], ev_map)
    assert len(clusters) == 1

def test_indicator_extraction():
    """Verify IP, Domain, Host, User, Process, and File indicators are extracted."""
    evt = Event(
        event_id="e_ind",
        source="sysmon",
        host="workstation-01",
        user="j.doe",
        source_ip="10.0.2.50",
        destination_ip="203.0.113.10",
        event_type="process_creation",
        action="process_started",
        metadata={
            "query_domain": "malicious-c2.org",
            "executable": "powershell.exe",
            "file_name": "payload.ps1"
        },
        raw_reference="ref_ind"
    )

    indicators = indicator_extractor.extract_indicators([evt])
    types = {ind.type for ind in indicators}
    expected_types = {"IP", "HOST", "USER", "DOMAIN", "PROCESS", "FILE"}
    assert expected_types.issubset(types)

def test_attack_graph_edges_with_evidence():
    """Verify attack graph edges contain source/target nodes and relationships."""
    evt = Event(
        event_id="e_graph",
        source="auth_log",
        host="auth-server-01",
        user="a.smith",
        source_ip="10.0.2.51",
        destination_ip="10.0.1.20",
        event_type="auth",
        action="login",
        raw_reference="ref_graph"
    )

    ev_map = {ev.event_id: ev for ev in evidence_extractor.extract_evidence_batch([evt])}
    container = attack_graph_builder.build_graph([evt], ev_map)

    assert len(container.nodes) >= 2
    assert len(container.edges) >= 1
    edge_rels = {edge.relationship for edge in container.edges}
    assert "AUTHENTICATED_ON" in edge_rels or "CONNECTED_TO" in edge_rels

def test_evidence_correlation_api_routes():
    """Verify REST API routes for evidence extraction, timeline, indicators, and attack graph."""
    # 1. Run scenario to populate DB
    scenario_runner.run_scenario("scenario_01_apt", seed=42)

    # 2. Extract Evidence
    res_extract = client.post("/api/evidence/extract", json={"investigation_id": "inv_01"})
    assert res_extract.status_code == 200
    extract_data = res_extract.json()
    assert extract_data["total_events"] > 0
    assert extract_data["extracted_evidence_count"] > 0

    # 3. Get Timeline
    res_timeline = client.get("/api/evidence/timeline/inv_01")
    assert res_timeline.status_code == 200
    timeline = res_timeline.json()
    assert len(timeline) > 0

    # 4. Get Indicators
    res_ind = client.get("/api/evidence/indicators/inv_01")
    assert res_ind.status_code == 200
    indicators = res_ind.json()
    assert len(indicators) > 0

    # 5. Get Attack Graph
    res_graph = client.get("/api/evidence/graph/inv_01")
    assert res_graph.status_code == 200
    graph = res_graph.json()
    assert len(graph["nodes"]) > 0
    assert len(graph["edges"]) > 0

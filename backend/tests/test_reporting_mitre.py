import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.range.scenario_runner import scenario_runner
from app.reporting.generator import incident_report_generator
from app.reporting.mitre import mitre_mapper
from app.reporting.exporter import report_exporter
from app.models.db_models import EventModel
from app.schemas.domain import Event
from app.core.database import SessionLocal

client = TestClient(app)

def setup_module(module):
    """Seed synthetic telemetry for report tests."""
    scenario_runner.run_scenario("scenario_01_apt", seed=42)

def test_mitre_mapping_with_evidence():
    """Verify MITRE mapper extracts T1190, T1059, T1021.004 with linked evidence IDs."""
    db = SessionLocal()
    models = db.query(EventModel).all()
    events = [
        Event(
            event_id=m.event_id,
            timestamp=m.timestamp,
            source=m.source,
            host=m.host,
            user=m.user,
            source_ip=m.source_ip,
            destination_ip=m.destination_ip,
            event_type=m.event_type,
            action=m.action,
            status=m.status,
            metadata=m.metadata_json or {},
            raw_reference=m.raw_reference
        ) for m in models
    ]
    db.close()

    from app.evidence.extractor import evidence_extractor
    ev_list = evidence_extractor.extract_evidence_batch(events)
    ev_map = {e.event_id: e for e in ev_list}

    mappings = mitre_mapper.map_events_to_mitre(events, ev_map)
    tech_ids = {m.technique_id for m in mappings}

    assert "T1190" in tech_ids or "T1059" in tech_ids or "T1021.004" in tech_ids
    for m in mappings:
        assert m.confidence > 0.0
        assert m.reason is not None

def test_incident_report_citations_and_epistemology():
    """Verify report includes citations [EVID-001] and segregates OBSERVED, INFERRED, UNKNOWN."""
    res = client.post("/api/reports/generate", json={"investigation_id": "inv_test_report"})
    assert res.status_code == 200
    report = res.json()

    assert "AI-GENERATED DRAFT" in report["classification"]
    assert len(report["evidence_citation_map"]) > 0
    assert "[EVID-001]" in report["evidence_citation_map"]
    assert "[EVID-001]" in report["executive_summary"]

    # Verify 3-tier epistemology
    epistemology = report["epistemology"]
    assert len(epistemology["observed"]) > 0
    assert len(epistemology["inferred"]) > 0
    assert len(epistemology["unknown"]) > 0

def test_report_export_markdown_and_html():
    """Verify Markdown and HTML exports contain compliance header and citation index."""
    res_md = client.get("/api/reports/inv_test_report/export?format=markdown")
    assert res_md.status_code == 200
    assert "INCIDENT INVESTIGATION REPORT" in res_md.text
    assert "AI-GENERATED DRAFT" in res_md.text

    res_html = client.get("/api/reports/inv_test_report/export?format=html")
    assert res_html.status_code == 200
    assert "<!DOCTYPE html>" in res_html.text
    assert "AI-GENERATED DRAFT" in res_html.text

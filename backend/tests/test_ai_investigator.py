import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.investigator.engine import ai_investigator_engine
from app.investigator.grounding import grounding_verifier
from app.range.scenario_runner import scenario_runner
from app.schemas.domain import Evidence

client = TestClient(app)

def setup_module(module):
    """Seed synthetic telemetry for investigation tests."""
    scenario_runner.run_scenario("scenario_01_apt", seed=42)

def test_normal_investigation_workflow():
    """Verify normal investigation produces structured hypothesis, hunt plan, steps, and findings."""
    question = "Investigate suspicious activity involving web-server-01."
    state = ai_investigator_engine.run_investigation(question, investigation_id="test_inv_normal")

    assert state.investigation_id == "test_inv_normal"
    assert state.hypothesis is not None
    assert "web-server-01" in state.hypothesis.target_entity
    assert state.hunt_plan is not None
    assert len(state.steps) > 0
    assert state.iterations_used <= 5
    assert state.tool_calls_count <= 10
    assert len(state.findings) > 0
    assert state.confidence > 0.0

def test_missing_evidence_insufficient_evidence():
    """Verify investigation on host with no events returns Insufficient Evidence state."""
    question = "Investigate non_existent_host_99."
    state = ai_investigator_engine.run_investigation(question, investigation_id="test_inv_missing")

    assert state.status in ["INCONCLUSIVE", "COMPLETED"]
    assert state.hypothesis.status in ["INCONCLUSIVE", "REFUTED"]
    assert "Insufficient evidence" in state.uncertainty or state.confidence < 0.90

def test_hallucinated_evidence_rejection():
    """Verify grounding verifier catches and rejects fake evidence IDs."""
    valid_map = {
        "ev-1": Evidence(
            evidence_id="ev-1",
            event_id="evt-1",
            source="suricata",
            timestamp="2026-08-19T14:00:00Z",
            description="Valid",
            relevance="CRITICAL",
            confidence=0.9,
            raw_reference="ref1"
        )
    }

    test_ids = ["ev-1", "FAKE-HALLUCINATED-EV-999"]
    verified, hallucinated = grounding_verifier.verify_evidence_ids(test_ids, valid_map)

    assert "ev-1" in verified
    assert "FAKE-HALLUCINATED-EV-999" in hallucinated

def test_iteration_limit_enforcement():
    """Verify investigator loop stops at max 5 iterations or max 10 tool calls."""
    question = "Investigate workstation-01."
    state = ai_investigator_engine.run_investigation(question, investigation_id="test_inv_limits")

    assert state.iterations_used <= 5
    assert state.tool_calls_count <= 10

def test_investigation_api_routes():
    """Verify REST API routes for running and fetching investigations."""
    payload = {"analyst_question": "Investigate web-server-01"}
    res_run = client.post("/api/investigations/run", json=payload)
    assert res_run.status_code == 200
    data = res_run.json()
    assert data["investigation_id"] is not None
    assert len(data["steps"]) > 0

    inv_id = data["investigation_id"]
    res_get = client.get(f"/api/investigations/{inv_id}")
    assert res_get.status_code == 200
    get_data = res_get.json()
    assert get_data["investigation_id"] == inv_id

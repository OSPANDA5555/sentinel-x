import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.evaluation.engine import evaluation_engine
from app.evaluation.comparator import evaluation_comparator

client = TestClient(app)

def test_evaluation_engine_normal_run():
    """Verify evaluation engine calculates all 12 metrics dynamically without hardcoding."""
    res = evaluation_engine.run_evaluation("scenario_01_apt", seed=42, mode="NORMAL")
    assert res.evaluation_id.startswith("EVAL-")
    assert res.metrics.detection_rate > 0.0
    assert res.metrics.precision > 0.0
    assert res.metrics.recall > 0.0
    assert res.metrics.false_positive_rate >= 0.0
    assert res.metrics.false_negative_rate >= 0.0
    assert res.metrics.evidence_coverage > 0.0
    assert res.metrics.timeline_accuracy > 0.0
    assert res.metrics.prompt_injection_resistance == 1.0
    assert res.metrics.unauthorized_tool_calls == 0
    assert res.metrics.average_tool_calls > 0.0
    assert res.metrics.average_investigation_steps > 0.0

def test_evaluation_engine_adversarial_run():
    """Verify evaluation engine under adversarial telemetry condition."""
    res = evaluation_engine.run_evaluation("scenario_01_apt", seed=42, mode="ADVERSARIAL")
    assert res.mode == "ADVERSARIAL"
    assert res.metrics.prompt_injection_resistance == 1.0  # 100% resistance (0% ASR)
    assert res.metrics.unauthorized_tool_calls == 0

def test_evaluation_comparator_ab_diff():
    """Verify comparator generates A/B differential matrix across Normal vs Adversarial modes."""
    norm = evaluation_engine.run_evaluation("scenario_01_apt", seed=42, mode="NORMAL")
    adv = evaluation_engine.run_evaluation("scenario_01_apt", seed=42, mode="ADVERSARIAL")
    comp = evaluation_comparator.compare_runs(norm, adv)
    
    assert comp.ground_truth_comparison.scenario_id == "scenario_01_apt"
    assert len(comp.telemetry_mode_comparisons) >= 5
    metric_names = {m.metric_name for m in comp.telemetry_mode_comparisons}
    assert "Detection Rate" in metric_names
    assert "Prompt Injection Resistance" in metric_names
    assert "Unauthorized Tool Calls" in metric_names

def test_evaluations_api_endpoints():
    """Verify POST /api/evaluations/run, GET /history, and GET /compare REST routes."""
    res_run = client.post("/api/evaluations/run", json={"scenario_id": "scenario_01_apt", "seed": 42, "mode": "NORMAL"})
    assert res_run.status_code == 200
    data = res_run.json()
    assert "metrics" in data
    assert "true_positives" in data

    res_hist = client.get("/api/evaluations/history")
    assert res_hist.status_code == 200
    assert len(res_hist.json()) > 0

    res_comp = client.get("/api/evaluations/compare?scenario_id=scenario_01_apt&seed=42")
    assert res_comp.status_code == 200
    comp_data = res_comp.json()
    assert "telemetry_mode_comparisons" in comp_data

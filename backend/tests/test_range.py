import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.range.topology import range_topology
from app.range.ground_truth import ground_truth_store
from app.range.scenario_runner import scenario_runner
from app.models.db_models import EventModel
from app.core.database import SessionLocal

client = TestClient(app)

def test_network_topology_hosts():
    """Verify all 7 designated synthetic hosts are configured with private IP profiles."""
    expected_hosts = {
        "web-server-01",
        "auth-server-01",
        "db-server-01",
        "workstation-01",
        "workstation-02",
        "jump-host-01",
        "siem-server"
    }
    configured_hosts = set(range_topology.hosts.keys())
    assert expected_hosts.issubset(configured_hosts)

    # Assert private IP subnet assignment
    for hostname in expected_hosts:
        host = range_topology.hosts[hostname]
        assert host.ip_address.startswith("10.0.")
        assert len(host.users) > 0
        assert len(host.services) > 0

def test_ground_truth_isolation():
    """Verify ground truth is stored separately and decoupled from normal event queries."""
    gt = ground_truth_store.get_ground_truth_for_eval("scenario_01_apt")
    assert gt is not None
    assert gt.attacker_ip == "203.0.113.10"
    assert len(gt.attack_sequence) == 10
    assert ground_truth_store.is_isolated() is True

def test_deterministic_scenario_generation():
    """Verify that running scenario produces exact same event counts deterministically."""
    status1 = scenario_runner.run_scenario("scenario_01_apt", seed=42)
    count1 = status1.total_events_generated
    assert status1.status == "COMPLETED"
    assert count1 > 100

    # Reset and run again with same seed
    scenario_runner.reset_scenario("scenario_01_apt")
    status2 = scenario_runner.run_scenario("scenario_01_apt", seed=42)
    count2 = status2.total_events_generated

    assert count1 == count2, "Deterministic scenario generation must yield identical event count"

def test_scenario_reset_behavior():
    """Verify reset purges all generated telemetry events from database."""
    scenario_runner.run_scenario("scenario_01_apt", seed=42)
    
    # Query database count
    db = SessionLocal()
    event_count_before = db.query(EventModel).count()
    db.close()
    assert event_count_before > 0

    # Reset
    reset_status = scenario_runner.reset_scenario("scenario_01_apt")
    assert reset_status.status == "IDLE"
    assert reset_status.total_events_generated == 0

    db = SessionLocal()
    event_count_after = db.query(EventModel).count()
    db.close()
    assert event_count_after == 0

def test_scenario_api_endpoints():
    """Verify GET /api/scenarios, POST /run, GET /status, POST /reset REST APIs."""
    # 1. List scenarios
    res_list = client.get("/api/scenarios")
    assert res_list.status_code == 200
    scenarios = res_list.json()
    assert len(scenarios) >= 1
    assert scenarios[0]["scenario_id"] == "scenario_01_apt"

    # 2. Run scenario
    res_run = client.post("/api/scenarios/scenario_01_apt/run", json={"seed": 42})
    assert res_run.status_code == 200
    run_data = res_run.json()
    assert run_data["status"] == "COMPLETED"
    assert run_data["total_events_generated"] > 0

    # 3. Check status
    res_status = client.get("/api/scenarios/scenario_01_apt/status")
    assert res_status.status_code == 200
    status_data = res_status.json()
    assert status_data["status"] == "COMPLETED"

    # 4. Reset scenario
    res_reset = client.post("/api/scenarios/scenario_01_apt/reset")
    assert res_reset.status_code == 200
    reset_data = res_reset.json()
    assert reset_data["status"] == "IDLE"
    assert reset_data["total_events_generated"] == 0

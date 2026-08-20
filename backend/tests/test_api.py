import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    """Verify GET /health returns expected payload schema."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "sentinel-x"
    assert "database" in data

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "SENTINEL-X AI SOC Platform API"

def test_list_tools_api():
    response = client.get("/api/tools")
    assert response.status_code == 200
    tools = response.json()
    assert len(tools) >= 9

def test_execute_tool_success_api():
    payload = {
        "tool_name": "get_ip_activity",
        "arguments": {"ip_address": "192.168.1.50"}
    }
    response = client.post("/api/tools/execute", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "EXECUTED"

def test_execute_tool_rejected_api():
    """Verify API returns 400 Bad Request when an unapproved tool is requested."""
    payload = {
        "tool_name": "delete_all_logs",
        "arguments": {}
    }
    response = client.post("/api/tools/execute", json=payload)
    assert response.status_code == 400
    data = response.json()
    assert data["detail"]["error"] == "ToolExecutionRejected"
    assert "delete_all_logs" in data["detail"]["tool_name"]

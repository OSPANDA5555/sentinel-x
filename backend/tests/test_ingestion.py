import pytest
import json
from fastapi.testclient import TestClient
from app.main import app
from app.ingestion.pipeline import ingestion_pipeline
from app.ingestion.parsers import (
    PCAPParser,
    AuthLogParser,
    SyslogProcessParser,
    DNSLogParser,
    WebLogParser
)
from tests.fixtures.telemetry_fixtures import (
    get_normal_event_fixture,
    get_malformed_event_fixture,
    get_missing_fields_fixture,
    get_unexpected_fields_fixture,
    get_timestamp_error_fixture,
    get_large_events_batch_fixture
)

client = TestClient(app)

def test_pcap_parser():
    """Test safe offline PCAP parsing with JSON fallback metadata."""
    sample_pcap_json = json.dumps([
        {
            "timestamp": "2026-08-19T14:00:00+00:00",
            "source_ip": "10.0.1.10",
            "destination_ip": "203.0.113.10",
            "source_port": 54321,
            "destination_port": 80,
            "protocol": "TCP",
            "dns_query": "c2-server.malicious.net"
        }
    ]).encode("utf-8")

    result = ingestion_pipeline.ingest_pcap_bytes(sample_pcap_json)
    assert result.accepted_count == 1
    assert result.rejected_count == 0

def test_auth_log_parser():
    """Test Linux authentication log parsing for SSH and Sudo."""
    ssh_line = "Aug 19 14:32:00 auth-server-01 sshd[1234]: Accepted publickey for ubuntu from 10.0.2.50 port 54321"
    parsed_ssh = AuthLogParser.parse_line(ssh_line)
    assert parsed_ssh["user"] == "ubuntu"
    assert parsed_ssh["source_ip"] == "10.0.2.50"
    assert parsed_ssh["action"] == "ssh_login_success"
    assert "raw_reference" in parsed_ssh

    sudo_line = "Aug 19 14:35:00 web-server-01 sudo: www-data : TTY=pts/1 ; PWD=/var/www ; USER=root ; COMMAND=/bin/bash"
    parsed_sudo = AuthLogParser.parse_line(sudo_line)
    assert parsed_sudo["user"] == "www-data"
    assert parsed_sudo["action"] == "sudo_command"

def test_syslog_process_parser():
    """Test Linux process and auditd log parsing."""
    auditd_line = 'type=EXECVE msg=audit(1692455520.123:45): a0="/bin/bash" a1="-c" a2="whoami"'
    parsed = SyslogProcessParser.parse_line(auditd_line)
    assert parsed["event_type"] == "process_creation"
    assert parsed["action"] == "process_execve"

def test_dns_log_parser():
    """Test DNS query log parsing."""
    dns_json = json.dumps({
        "timestamp": "2026-08-19T14:30:00+00:00",
        "client_ip": "10.0.2.50",
        "dns_server": "10.0.1.20",
        "query_domain": "internal.corp.local",
        "record_type": "A"
    })
    parsed = DNSLogParser.parse_line(dns_json)
    assert parsed["metadata"]["query_domain"] == "internal.corp.local"
    assert parsed["source_ip"] == "10.0.2.50"

def test_web_log_parser():
    """Test Nginx combined web access log parsing."""
    log_line = '10.0.2.50 - - [19/Aug/2026:14:30:00 +0000] "GET /index.html HTTP/1.1" 200 1024 "-" "Mozilla/5.0"'
    parsed = WebLogParser.parse_line(log_line)
    assert parsed["source_ip"] == "10.0.2.50"
    assert parsed["metadata"]["status_code"] == 200
    assert parsed["metadata"]["uri"] == "/index.html"

def test_normal_event_fixture_ingestion():
    fixture = get_normal_event_fixture()
    result = ingestion_pipeline.ingest_log_batch([fixture])
    assert result.accepted_count == 1
    assert result.rejected_count == 0

def test_malformed_event_fixture_rejection():
    """Verify malformed event (invalid IP) is safely rejected without crashing pipeline."""
    fixture = get_malformed_event_fixture()
    result = ingestion_pipeline.ingest_log_batch([fixture])
    assert result.rejected_count == 1
    assert len(result.errors) == 1
    assert "Invalid IP address" in result.errors[0]["reason"]

def test_missing_fields_fixture_rejection():
    """Verify missing required fields fail validation."""
    fixture = get_missing_fields_fixture()
    result = ingestion_pipeline.ingest_log_batch([fixture])
    assert result.rejected_count == 1
    assert "Missing required field" in result.errors[0]["reason"]

def test_unexpected_fields_fixture_ingestion():
    """Verify unexpected extra fields are safely ignored/normalized without crashing."""
    fixture = get_unexpected_fields_fixture()
    result = ingestion_pipeline.ingest_log_batch([fixture])
    assert result.accepted_count == 1

def test_timestamp_error_fixture_rejection():
    """Verify invalid timestamp strings fail validation safely."""
    fixture = get_timestamp_error_fixture()
    result = ingestion_pipeline.ingest_log_batch([fixture])
    assert result.rejected_count == 1
    assert "Unparseable timestamp" in result.errors[0]["reason"]

def test_large_events_batch_ingestion():
    """Verify large batch of 200 events ingests cleanly."""
    batch = get_large_events_batch_fixture(200)
    result = ingestion_pipeline.ingest_log_batch(batch)
    assert result.accepted_count == 200
    assert result.rejected_count == 0

def test_ingestion_api_routes():
    """Test POST /api/ingestion/logs REST endpoint."""
    payload = {
        "raw_logs": "Aug 19 14:32:00 auth-server-01 sshd[1234]: Accepted publickey for ubuntu from 10.0.2.50 port 54321",
        "log_type": "auth",
        "default_host": "auth-server-01"
    }
    response = client.post("/api/ingestion/logs", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["accepted_count"] == 1
    assert data["rejected_count"] == 0

from typing import Dict, Any, List
from datetime import datetime, timezone

def get_normal_event_fixture() -> Dict[str, Any]:
    return {
        "source": "auth_log",
        "host": "auth-server-01",
        "user": "ubuntu",
        "source_ip": "10.0.2.50",
        "destination_ip": "10.0.1.20",
        "event_type": "authentication",
        "action": "ssh_login_success",
        "status": "success",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metadata": {"auth_method": "publickey", "port": 22},
        "raw_reference": "raw_auth_log_fixture_01"
    }

def get_malformed_event_fixture() -> Dict[str, Any]:
    return {
        "source": "auth_log",
        "host": "auth-server-01",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source_ip": "999.888.777.666",  # Invalid IP address
        "destination_ip": "10.0.1.20",
        "event_type": "authentication",
        "action": "ssh_login_success",
        "raw_reference": "raw_malformed_fixture_02"
    }

def get_missing_fields_fixture() -> Dict[str, Any]:
    return {
        "source": "auth_log",
        # Missing 'host', 'event_type', 'action'
        "source_ip": "10.0.2.50",
        "raw_reference": "raw_missing_fields_fixture_03"
    }

def get_unexpected_fields_fixture() -> Dict[str, Any]:
    return {
        "source": "sysmon",
        "host": "workstation-01",
        "user": "j.doe",
        "event_type": "process_creation",
        "action": "cmd_started",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "raw_reference": "raw_unexpected_fields_fixture_04",
        "extra_unsupported_field_1": "random_payload",
        "extra_unsupported_field_2": 123456
    }

def get_timestamp_error_fixture() -> Dict[str, Any]:
    return {
        "source": "nginx_web",
        "host": "web-server-01",
        "event_type": "web_request",
        "action": "GET /index.html",
        "timestamp": "INVALID_TIMESTAMP_FORMAT_STRING_XYZ",
        "raw_reference": "raw_timestamp_error_fixture_05"
    }

def get_large_events_batch_fixture(count: int = 200) -> List[Dict[str, Any]]:
    batch = []
    base_ts = datetime.now(timezone.utc)
    for i in range(count):
        batch.append({
            "source": "suricata",
            "host": "web-server-01",
            "user": None,
            "source_ip": f"10.0.1.{(i % 20) + 1}",
            "destination_ip": "203.0.113.10",
            "event_type": "network_flow",
            "action": "packet_captured",
            "status": "observed",
            "timestamp": base_ts.isoformat(),
            "metadata": {"frame_id": i, "bytes": 1024 + i},
            "raw_reference": f"large_batch_raw_ref_{i}"
        })
    return batch

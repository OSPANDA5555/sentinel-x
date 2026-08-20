from pydantic import BaseModel, Field
from typing import Dict, Any, List

class ToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: Dict[str, Any]
    read_only: bool = True
    authorization_required: bool = True

APPROVED_TOOLS: List[ToolDefinition] = [
    ToolDefinition(
        name="search_auth_events",
        description="Search authentication telemetry (SSH, Windows Logon, PAM, Kerberos) by user, host, or IP.",
        input_schema={
            "type": "object",
            "properties": {
                "user": {"type": "string", "description": "Target username"},
                "host": {"type": "string", "description": "Target host/hostname"},
                "source_ip": {"type": "string", "description": "Source IP address"},
                "status": {"type": "string", "enum": ["success", "failed", "any"], "default": "any"},
                "time_range_seconds": {"type": "integer", "default": 3600},
                "limit": {"type": "integer", "default": 100}
            },
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="search_network_events",
        description="Query netflow, firewall, and Suricata network connection logs.",
        input_schema={
            "type": "object",
            "properties": {
                "source_ip": {"type": "string"},
                "destination_ip": {"type": "string"},
                "destination_port": {"type": "integer"},
                "protocol": {"type": "string", "enum": ["TCP", "UDP", "ICMP", "ANY"], "default": "ANY"},
                "limit": {"type": "integer", "default": 100}
            },
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="search_dns_events",
        description="Search Zeek/bind DNS resolution logs for queried domains or client IPs.",
        input_schema={
            "type": "object",
            "properties": {
                "query_domain": {"type": "string"},
                "client_ip": {"type": "string"},
                "record_type": {"type": "string", "default": "ANY"},
                "limit": {"type": "integer", "default": 100}
            },
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="search_process_events",
        description="Search Sysmon / Auditd process execution events and parent-child tree relationship.",
        input_schema={
            "type": "object",
            "properties": {
                "host": {"type": "string"},
                "process_name": {"type": "string"},
                "command_line_query": {"type": "string"},
                "user": {"type": "string"},
                "limit": {"type": "integer", "default": 100}
            },
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="search_web_events",
        description="Query HTTP web server (Nginx, Apache, IIS) and WAF request logs.",
        input_schema={
            "type": "object",
            "properties": {
                "uri_path": {"type": "string"},
                "client_ip": {"type": "string"},
                "status_code": {"type": "integer"},
                "user_agent": {"type": "string"},
                "limit": {"type": "integer", "default": 100}
            },
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="get_host_timeline",
        description="Retrieve chronological timeline of all telemetry events on a specific host.",
        input_schema={
            "type": "object",
            "properties": {
                "host": {"type": "string"},
                "start_time": {"type": "string", "format": "date-time"},
                "end_time": {"type": "string", "format": "date-time"},
                "limit": {"type": "integer", "default": 200}
            },
            "required": ["host"],
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="get_ip_activity",
        description="Summarize total inbound and outbound network activity for an IP address.",
        input_schema={
            "type": "object",
            "properties": {
                "ip_address": {"type": "string"}
            },
            "required": ["ip_address"],
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="get_user_activity",
        description="Retrieve login history, active sessions, and elevated privilege events for a user.",
        input_schema={
            "type": "object",
            "properties": {
                "username": {"type": "string"}
            },
            "required": ["username"],
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    ),
    ToolDefinition(
        name="get_related_events",
        description="Perform graph correlation to retrieve events correlated by IP, host, session, or time window.",
        input_schema={
            "type": "object",
            "properties": {
                "event_id": {"type": "string"},
                "depth": {"type": "integer", "default": 2}
            },
            "required": ["event_id"],
            "additionalProperties": False
        },
        read_only=True,
        authorization_required=True
    )
]

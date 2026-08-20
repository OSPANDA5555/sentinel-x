import re
from datetime import datetime, timezone
from typing import Dict, Any, List
from app.ingestion.validator import IngestionValidationError

# Patterns for Auditd / Sysmon process creation logs
AUDITD_EXECVE_PATTERN = re.compile(r'type=EXECVE.*a0="([^"]+)".*a1="([^"]*)".*a2="([^"]*)".*')
SYSLOG_PROC_PATTERN = re.compile(r'(\S+)\s+(\S+)\s+systemd\[\d+\]:\s+Started\s+(.+)\.')

class SyslogProcessParser:
    """Parser for Linux System and Auditd Process execution logs."""

    @classmethod
    def parse_line(cls, line: str, default_host: str = "web-server-01", line_idx: int = 1) -> Dict[str, Any]:
        line_clean = line.strip()
        if not line_clean:
            raise IngestionValidationError("Empty syslog process line", raw_data=line)

        raw_ref = f"syslog_process_line_{line_idx}: {line_clean}"

        # 1. Auditd EXECVE process creation
        if "type=EXECVE" in line_clean:
            m = AUDITD_EXECVE_PATTERN.search(line_clean)
            cmd = m.group(1) if m else "unknown_process"
            args = f"{m.group(2)} {m.group(3)}".strip() if m else ""
            return {
                "timestamp": datetime.now(timezone.utc),
                "source": "auditd",
                "host": default_host,
                "user": "root",
                "source_ip": None,
                "destination_ip": None,
                "event_type": "process_creation",
                "action": "process_execve",
                "status": "observed",
                "metadata": {"executable": cmd, "arguments": args},
                "raw_reference": raw_ref
            }

        # 2. Syslog Systemd Service Start
        m_sys = SYSLOG_PROC_PATTERN.search(line_clean)
        if m_sys:
            service_name = m_sys.group(3)
            return {
                "timestamp": datetime.now(timezone.utc),
                "source": "syslog",
                "host": default_host,
                "user": "root",
                "source_ip": None,
                "destination_ip": None,
                "event_type": "process_creation",
                "action": "service_started",
                "status": "success",
                "metadata": {"service_name": service_name},
                "raw_reference": raw_ref
            }

        # Fallback generic process/syslog event
        return {
            "timestamp": datetime.now(timezone.utc),
            "source": "syslog",
            "host": default_host,
            "user": "system",
            "source_ip": None,
            "destination_ip": None,
            "event_type": "process_creation",
            "action": "log_entry",
            "status": "observed",
            "metadata": {"raw_line": line_clean},
            "raw_reference": raw_ref
        }

    @classmethod
    def parse_batch(cls, text_content: str, default_host: str = "web-server-01") -> List[Dict[str, Any]]:
        lines = [l for l in text_content.splitlines() if l.strip()]
        results = []
        for idx, l in enumerate(lines, 1):
            try:
                parsed = cls.parse_line(l, default_host=default_host, line_idx=idx)
                results.append(parsed)
            except IngestionValidationError:
                continue
        return results

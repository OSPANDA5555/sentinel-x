import re
from datetime import datetime, timezone
from typing import Dict, Any, List
from app.ingestion.validator import IngestionValidationError

# Patterns for SSH Accepted/Failed logins & sudo privilege commands
SSHD_SUCCESS_PATTERN = re.compile(r'sshd\[\d+\]:\s+Accepted\s+(password|publickey)\s+for\s+(\S+)\s+from\s+(\S+)\s+port\s+(\d+)')
SSHD_FAILED_PATTERN = re.compile(r'sshd\[\d+\]:\s+Failed\s+(password|publickey)\s+for\s+(invalid user\s+)?(\S+)\s+from\s+(\S+)\s+port\s+(\d+)')
SUDO_PATTERN = re.compile(r'sudo:\s+(\S+)\s+:\s+TTY=\S+\s+;\s+PWD=\S+\s+;\s+USER=(\S+)\s+;\s+COMMAND=(.+)')

class AuthLogParser:
    """Parser for Linux Authentication logs (/var/log/auth.log, sshd, sudo, PAM)."""

    @classmethod
    def parse_line(cls, line: str, default_host: str = "auth-server-01", line_idx: int = 1) -> Dict[str, Any]:
        line_clean = line.strip()
        if not line_clean:
            raise IngestionValidationError("Empty log line", raw_data=line)

        raw_ref = f"auth_log_line_{line_idx}: {line_clean}"

        # 1. SSH Accepted Login
        m_acc = SSHD_SUCCESS_PATTERN.search(line_clean)
        if m_acc:
            auth_method, user, src_ip, src_port = m_acc.groups()
            return {
                "timestamp": cls._extract_syslog_timestamp(line_clean),
                "source": "auth_log",
                "host": default_host,
                "user": user,
                "source_ip": src_ip,
                "destination_ip": "10.0.1.20",
                "event_type": "authentication",
                "action": "ssh_login_success",
                "status": "success",
                "metadata": {"auth_method": auth_method, "source_port": int(src_port)},
                "raw_reference": raw_ref
            }

        # 2. SSH Failed Login
        m_fail = SSHD_FAILED_PATTERN.search(line_clean)
        if m_fail:
            auth_method, _inv, user, src_ip, src_port = m_fail.groups()
            return {
                "timestamp": cls._extract_syslog_timestamp(line_clean),
                "source": "auth_log",
                "host": default_host,
                "user": user,
                "source_ip": src_ip,
                "destination_ip": "10.0.1.20",
                "event_type": "authentication",
                "action": "ssh_login_failed",
                "status": "failed",
                "metadata": {"auth_method": auth_method, "source_port": int(src_port)},
                "raw_reference": raw_ref
            }

        # 3. Sudo Execution
        m_sudo = SUDO_PATTERN.search(line_clean)
        if m_sudo:
            user, target_user, command = m_sudo.groups()
            return {
                "timestamp": cls._extract_syslog_timestamp(line_clean),
                "source": "auth_log",
                "host": default_host,
                "user": user,
                "source_ip": None,
                "destination_ip": None,
                "event_type": "privilege_elevation",
                "action": "sudo_command",
                "status": "success",
                "metadata": {"target_user": target_user, "command": command},
                "raw_reference": raw_ref
            }

        # Fallback generic auth log line
        return {
            "timestamp": cls._extract_syslog_timestamp(line_clean),
            "source": "auth_log",
            "host": default_host,
            "user": "system",
            "source_ip": None,
            "destination_ip": None,
            "event_type": "authentication",
            "action": "log_entry",
            "status": "observed",
            "metadata": {"raw_line": line_clean},
            "raw_reference": raw_ref
        }

    @classmethod
    def parse_batch(cls, text_content: str, default_host: str = "auth-server-01") -> List[Dict[str, Any]]:
        lines = [l for l in text_content.splitlines() if l.strip()]
        results = []
        for idx, l in enumerate(lines, 1):
            try:
                parsed = cls.parse_line(l, default_host=default_host, line_idx=idx)
                results.append(parsed)
            except IngestionValidationError:
                continue
        return results

    @staticmethod
    def _extract_syslog_timestamp(line: str) -> datetime:
        parts = line.split()
        if len(parts) >= 3:
            ts_candidate = f"{parts[0]} {parts[1]} {parts[2]}"
            try:
                dt = datetime.strptime(ts_candidate, "%b %d %H:%M:%S")
                return dt.replace(year=datetime.now(timezone.utc).year, tzinfo=timezone.utc)
            except ValueError:
                pass
        return datetime.now(timezone.utc)

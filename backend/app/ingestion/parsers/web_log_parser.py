import re
from datetime import datetime, timezone
from typing import Dict, Any, List
from app.ingestion.validator import IngestionValidationError

# Nginx/Apache Combined Log Format: 192.168.1.100 - - [19/Aug/2026:14:32:00 +0000] "GET /index.html HTTP/1.1" 200 1024 "-" "Mozilla/5.0"
COMBINED_LOG_PATTERN = re.compile(
    r'^(\S+)\s+\S+\s+(\S+)\s+\[([^\]]+)\]\s+"(\S+)\s+(\S+)\s+([^"]+)"\s+(\d+)\s+(\d+|-)\s+"([^"]*)"\s+"([^"]*)"'
)

class WebLogParser:
    """Parser for Nginx, Apache, and Web Application Access/Error logs."""

    @classmethod
    def parse_line(cls, line: str, default_host: str = "web-server-01", line_idx: int = 1) -> Dict[str, Any]:
        line_clean = line.strip()
        if not line_clean:
            raise IngestionValidationError("Empty web log line", raw_data=line)

        raw_ref = f"web_log_line_{line_idx}: {line_clean}"

        m = COMBINED_LOG_PATTERN.search(line_clean)
        if m:
            src_ip, user, ts_str, method, uri, http_ver, status_code, bytes_sent, referer, user_agent = m.groups()
            
            try:
                ts = datetime.strptime(ts_str, "%d/%b/%Y:%H:%M:%S %z")
            except ValueError:
                ts = datetime.now(timezone.utc)

            return {
                "timestamp": ts,
                "source": "nginx_web",
                "host": default_host,
                "user": user if user != "-" else None,
                "source_ip": src_ip,
                "destination_ip": "10.0.1.10",
                "event_type": "web_request",
                "action": f"{method} {uri}",
                "status": f"{status_code}",
                "metadata": {
                    "method": method,
                    "uri": uri,
                    "status_code": int(status_code),
                    "bytes_sent": int(bytes_sent) if bytes_sent.isdigit() else 0,
                    "referer": referer,
                    "user_agent": user_agent
                },
                "raw_reference": raw_ref
            }

        # Fallback generic web log
        return {
            "timestamp": datetime.now(timezone.utc),
            "source": "nginx_web",
            "host": default_host,
            "user": None,
            "source_ip": "10.0.2.50",
            "destination_ip": "10.0.1.10",
            "event_type": "web_request",
            "action": "web_access",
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

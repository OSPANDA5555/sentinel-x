import re
import json
from datetime import datetime, timezone
from typing import Dict, Any, List
from app.ingestion.validator import IngestionValidationError

# Pattern for Zeek TSV dns.log lines or BIND query logs
ZEEK_DNS_TSV = re.compile(r'^(\S+)\s+(\S+)\s+(\S+)\s+(\d+)\s+(\S+)\s+(\d+)\s+\S+\s+\S+\s+(\S+)\s+(\S+)\s+(\S+)')

class DNSLogParser:
    """Parser for DNS query resolution logs (Zeek dns.log, BIND query log)."""

    @classmethod
    def parse_line(cls, line: str, default_host: str = "web-server-01", line_idx: int = 1) -> Dict[str, Any]:
        line_clean = line.strip()
        if not line_clean:
            raise IngestionValidationError("Empty DNS log line", raw_data=line)

        raw_ref = f"dns_log_line_{line_idx}: {line_clean}"

        # 1. Structured JSON DNS log line
        if line_clean.startswith("{"):
            try:
                data = json.loads(line_clean)
                return {
                    "timestamp": datetime.fromisoformat(data.get("timestamp", datetime.now(timezone.utc).isoformat())),
                    "source": "zeek_dns",
                    "host": data.get("host", default_host),
                    "user": None,
                    "source_ip": data.get("client_ip") or data.get("source_ip", "10.0.1.10"),
                    "destination_ip": data.get("dns_server") or data.get("destination_ip", "10.0.1.20"),
                    "event_type": "dns_resolution",
                    "action": "query",
                    "status": "resolved",
                    "metadata": {
                        "query_domain": data.get("query") or data.get("query_domain", "example.corp"),
                        "record_type": data.get("record_type", "A"),
                        "answers": data.get("answers", [])
                    },
                    "raw_reference": raw_ref
                }
            except json.JSONDecodeError:
                pass

        # 2. Zeek TSV dns.log format
        m_zeek = ZEEK_DNS_TSV.search(line_clean)
        if m_zeek:
            ts_str, uid, src_ip, src_port, dst_ip, dst_port, qtype, query, rcode = m_zeek.groups()
            try:
                ts = datetime.fromtimestamp(float(ts_str), tz=timezone.utc)
            except ValueError:
                ts = datetime.now(timezone.utc)

            return {
                "timestamp": ts,
                "source": "zeek_dns",
                "host": default_host,
                "user": None,
                "source_ip": src_ip,
                "destination_ip": dst_ip,
                "event_type": "dns_resolution",
                "action": "query",
                "status": "resolved" if rcode == "0" else "nxdomain",
                "metadata": {
                    "query_domain": query,
                    "record_type": qtype,
                    "source_port": int(src_port),
                    "destination_port": int(dst_port)
                },
                "raw_reference": raw_ref
            }

        # Fallback BIND query log pattern: "client 10.0.2.50#54321 (internal.corp.local): query: internal.corp.local IN A"
        if "query:" in line_clean:
            match_client = re.search(r'client\s+(\S+)#\d+.*query:\s+(\S+)\s+\S+\s+(\S+)', line_clean)
            if match_client:
                src_ip, query_domain, record_type = match_client.groups()
                return {
                    "timestamp": datetime.now(timezone.utc),
                    "source": "bind_dns",
                    "host": default_host,
                    "user": None,
                    "source_ip": src_ip,
                    "destination_ip": "10.0.1.20",
                    "event_type": "dns_resolution",
                    "action": "query",
                    "status": "resolved",
                    "metadata": {"query_domain": query_domain, "record_type": record_type},
                    "raw_reference": raw_ref
                }

        # Generic DNS query log line
        return {
            "timestamp": datetime.now(timezone.utc),
            "source": "dns_log",
            "host": default_host,
            "user": None,
            "source_ip": "10.0.1.10",
            "destination_ip": "10.0.1.20",
            "event_type": "dns_resolution",
            "action": "query",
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

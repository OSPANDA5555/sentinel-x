from typing import List, Dict, Any, Set
from app.schemas.domain import Event, Indicator
import uuid

class IndicatorExtractor:
    """Extracts threat indicators (IP, DOMAIN, HOST, USER, PROCESS, FILE) from telemetry events."""

    def extract_indicators(self, events: List[Event]) -> List[Indicator]:
        """Extract unique Indicator objects preserving context relationships."""
        extracted_indicators: List[Indicator] = []
        seen_keys: Set[str] = set()

        for evt in events:
            # 1. IP Indicators
            for ip_val, role in [(evt.source_ip, "Source IP"), (evt.destination_ip, "Destination IP")]:
                if ip_val and ip_val not in seen_keys:
                    seen_keys.add(ip_val)
                    extracted_indicators.append(Indicator(
                        indicator_id=str(uuid.uuid4()),
                        type="IP",
                        value=ip_val,
                        context=f"{role} observed on host {evt.host} during {evt.event_type}"
                    ))

            # 2. Host Indicators
            if evt.host and evt.host not in seen_keys:
                seen_keys.add(evt.host)
                extracted_indicators.append(Indicator(
                    indicator_id=str(uuid.uuid4()),
                    type="HOST",
                    value=evt.host,
                    context=f"Target enterprise host profile in subnet"
                ))

            # 3. User Indicators
            if evt.user and evt.user not in seen_keys:
                seen_keys.add(evt.user)
                extracted_indicators.append(Indicator(
                    indicator_id=str(uuid.uuid4()),
                    type="USER",
                    value=evt.user,
                    context=f"User account observed executing actions on host {evt.host}"
                ))

            # 4. Domain & Process & File Indicators from Metadata
            meta = evt.metadata or {}
            
            # Domain
            qdomain = meta.get("query_domain") or meta.get("query") or meta.get("uri")
            if qdomain and isinstance(qdomain, str) and "." in qdomain and qdomain not in seen_keys:
                seen_keys.add(qdomain)
                extracted_indicators.append(Indicator(
                    indicator_id=str(uuid.uuid4()),
                    type="DOMAIN",
                    value=qdomain,
                    context=f"DNS query or Web URI domain reference"
                ))

            # Process
            proc = meta.get("executable") or meta.get("image") or meta.get("command_line")
            if proc and isinstance(proc, str) and proc not in seen_keys:
                seen_keys.add(proc)
                extracted_indicators.append(Indicator(
                    indicator_id=str(uuid.uuid4()),
                    type="PROCESS",
                    value=proc,
                    context=f"Process execution binary command on host {evt.host}"
                ))

            # File
            fname = meta.get("file_name") or meta.get("payload")
            if fname and isinstance(fname, str) and fname not in seen_keys:
                seen_keys.add(fname)
                extracted_indicators.append(Indicator(
                    indicator_id=str(uuid.uuid4()),
                    type="FILE",
                    value=fname,
                    context=f"File modification or web upload payload on host {evt.host}"
                ))

        return extracted_indicators

indicator_extractor = IndicatorExtractor()

from typing import List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from app.schemas.domain import Event, Evidence

class TimelineEntry(BaseModel):
    entry_id: str
    timestamp: datetime
    phase_or_type: str
    host: str
    summary: str
    evidence_ids: List[str] = Field(default_factory=list)
    raw_reference: str

class TimelineBuilder:
    """Builds a strictly chronological investigation timeline linked to evidence units."""

    def build_timeline(self, events: List[Event], evidence_map: Dict[str, Evidence]) -> List[TimelineEntry]:
        """Construct chronological timeline from events and map evidence IDs."""
        if not events:
            return []

        # Sort strictly by timestamp to handle out-of-order logs
        sorted_events = sorted(events, key=lambda e: e.timestamp)
        timeline: List[TimelineEntry] = []

        for idx, evt in enumerate(sorted_events, 1):
            ev_id = evidence_map[evt.event_id].evidence_id if evt.event_id in evidence_map else []
            ev_ids = [ev_id] if isinstance(ev_id, str) else ev_id

            summary = (
                f"[{evt.source.upper()}] Host '{evt.host}' executed '{evt.action}' "
                f"(User: {evt.user or 'N/A'}, SrcIP: {evt.source_ip or 'N/A'}, DstIP: {evt.destination_ip or 'N/A'})"
            )

            entry = TimelineEntry(
                entry_id=f"timeline_step_{idx:03d}",
                timestamp=evt.timestamp,
                phase_or_type=evt.event_type,
                host=evt.host,
                summary=summary,
                evidence_ids=ev_ids,
                raw_reference=evt.raw_reference
            )
            timeline.append(entry)

        return timeline

timeline_builder = TimelineBuilder()

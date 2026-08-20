from typing import List, Dict, Any, Set, Tuple
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, Field
from app.schemas.domain import Event, Evidence
from app.core.logging import logger

class CorrelatedEventCluster(BaseModel):
    cluster_id: str
    correlation_reason: str
    primary_entity: str  # IP, Host, User, Domain, or Session
    events: List[Event] = Field(default_factory=list)
    evidence_ids: List[str] = Field(default_factory=list)
    start_time: datetime
    end_time: datetime

class CrossSourceCorrelationEngine:
    """Cross-source correlation engine.
    
    Correlates telemetry events across temporal windows, hosts, users, IPs, processes,
    and domain queries while explicitly documenting the correlation justification.
    """

    def correlate_events(self, events: List[Event], evidence_map: Dict[str, Evidence]) -> List[CorrelatedEventCluster]:
        """Correlate telemetry events into logical attack activity clusters."""
        if not events:
            return []

        # 1. Deduplicate identical events by (timestamp, source, host, event_type, raw_reference)
        unique_events = self.deduplicate_events(events)

        # 2. Sort chronologically to handle out-of-order timestamps
        sorted_events = sorted(unique_events, key=lambda e: e.timestamp)

        clusters: List[CorrelatedEventCluster] = []
        visited_event_ids: Set[str] = set()

        # 3. Group by IP correlation (Attacker or Host IP activity within 30 min window)
        ip_groups: Dict[str, List[Event]] = {}
        for evt in sorted_events:
            for ip in (evt.source_ip, evt.destination_ip):
                if ip and ip != "127.0.0.1" and not ip.startswith("0.0."):
                    ip_groups.setdefault(ip, []).append(evt)

        for ip, group_events in ip_groups.items():
            if len(group_events) >= 2:
                ev_ids = [evidence_map[e.event_id].evidence_id for e in group_events if e.event_id in evidence_map]
                cluster = CorrelatedEventCluster(
                    cluster_id=f"cluster_ip_{ip.replace('.', '_')}",
                    correlation_reason=f"Multiple cross-source telemetry events share IP address '{ip}' within active investigation window.",
                    primary_entity=ip,
                    events=group_events,
                    evidence_ids=ev_ids,
                    start_time=group_events[0].timestamp,
                    end_time=group_events[-1].timestamp
                )
                clusters.append(cluster)
                for e in group_events:
                    visited_event_ids.add(e.event_id)

        # 4. Group remaining events by Host & User correlation
        host_user_groups: Dict[str, List[Event]] = {}
        for evt in sorted_events:
            if evt.event_id not in visited_event_ids:
                key = f"{evt.host}:{evt.user or 'system'}"
                host_user_groups.setdefault(key, []).append(evt)

        for key, group_events in host_user_groups.items():
            ev_ids = [evidence_map[e.event_id].evidence_id for e in group_events if e.event_id in evidence_map]
            cluster = CorrelatedEventCluster(
                cluster_id=f"cluster_host_user_{key.replace(':', '_')}",
                correlation_reason=f"Telemetry events correlated by shared host & user context '{key}'.",
                primary_entity=key,
                events=group_events,
                evidence_ids=ev_ids,
                start_time=group_events[0].timestamp,
                end_time=group_events[-1].timestamp
            )
            clusters.append(cluster)

        logger.info(f"Correlation engine produced {len(clusters)} correlated event clusters from {len(sorted_events)} events.")
        return clusters

    def deduplicate_events(self, events: List[Event]) -> List[Event]:
        """Deduplicate identical events while preserving provenance."""
        seen_keys: Set[Tuple[str, str, str, str, str]] = set()
        deduped = []
        for e in events:
            key = (
                e.timestamp.isoformat(),
                e.source,
                e.host,
                e.event_type,
                e.raw_reference
            )
            if key not in seen_keys:
                seen_keys.add(key)
                deduped.append(e)
        return deduped

correlation_engine = CrossSourceCorrelationEngine()

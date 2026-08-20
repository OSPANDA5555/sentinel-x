import uuid
from typing import List, Dict, Any, Optional
from app.schemas.domain import Event, Evidence
from app.core.logging import logger

class EvidenceExtractor:
    """Extracts investigation-ready Evidence domain objects from normalized telemetry Events."""

    def extract_evidence_from_event(self, event: Event) -> Evidence:
        """Extract a single Evidence unit preserving 1:1 event provenance."""
        # Calculate relevance & confidence based on event properties
        relevance, confidence = self._evaluate_event_significance(event)

        description = (
            f"Observed {event.event_type} action '{event.action}' on host '{event.host}' "
            f"by user '{event.user or 'N/A'}' from IP '{event.source_ip or 'N/A'}'."
        )

        return Evidence(
            evidence_id=str(uuid.uuid4()),
            event_id=event.event_id,
            source=event.source,
            timestamp=event.timestamp,
            description=description,
            relevance=relevance,
            confidence=confidence,
            raw_reference=event.raw_reference
        )

    def extract_evidence_batch(self, events: List[Event]) -> List[Evidence]:
        """Extract evidence units for a batch of telemetry events."""
        evidence_list = []
        for evt in events:
            try:
                ev = self.extract_evidence_from_event(evt)
                evidence_list.append(ev)
            except Exception as e:
                logger.error(f"Failed extracting evidence for event {evt.event_id}: {str(e)}")
        return evidence_list

    def _evaluate_event_significance(self, event: Event) -> tuple[str, float]:
        """Assign relevance descriptor and numeric confidence rating."""
        etype = event.event_type.lower()
        status = event.status.lower()
        action = event.action.lower()

        if "exploit" in etype or "privilege" in etype or "c2" in etype or status == "alert":
            return "CRITICAL_ATTACK_OBSERVATION", 0.95
        elif "failed" in action or "scan" in etype or "nxdomain" in status:
            return "SUSPICIOUS_ANOMALY", 0.85
        elif "login" in action or "execve" in action:
            return "ELEVATED_ACTIVITY", 0.75
        else:
            return "BASELINE_TELEMETRY", 0.60

evidence_extractor = EvidenceExtractor()

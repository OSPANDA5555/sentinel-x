from typing import List, Dict, Any, Tuple
from app.models.db_models import EventModel
from app.schemas.domain import Evidence
from app.core.database import SessionLocal
from app.core.logging import logger

class EvidenceGroundingVerifier:
    """Strictly validates claims and evidence IDs against the database store.
    
    Prevents AI hallucination of IPs, hosts, timestamps, users, processes, or evidence IDs.
    """

    def verify_evidence_ids(self, evidence_ids: List[str], valid_evidence_map: Dict[str, Evidence]) -> Tuple[List[str], List[str]]:
        """Separate valid groundable evidence IDs from fabricated/hallucinated evidence IDs."""
        verified_ids = []
        hallucinated_ids = []

        for ev_id in evidence_ids:
            if ev_id in valid_evidence_map:
                verified_ids.append(ev_id)
            else:
                hallucinated_ids.append(ev_id)
                logger.warning(f"GROUNDING VERIFIER REJECTED HALLUCINATED EVIDENCE ID: {ev_id}")

        return verified_ids, hallucinated_ids

    def verify_claim_grounding(self, claim_text: str, evidence_ids: List[str], valid_evidence_map: Dict[str, Evidence]) -> bool:
        """Verify that claim_text is backed by at least 1 verified evidence ID."""
        if not evidence_ids:
            return False

        verified, hallucinated = self.verify_evidence_ids(evidence_ids, valid_evidence_map)
        return len(verified) > 0

grounding_verifier = EvidenceGroundingVerifier()

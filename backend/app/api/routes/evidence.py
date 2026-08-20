from fastapi import APIRouter
from typing import List
from app.schemas.domain import Evidence

router = APIRouter(prefix="/api/evidence", tags=["evidence"])

@router.get("", response_model=List[Evidence])
def list_evidence():
    """List investigation evidence objects (Stub for Phase 1)."""
    return []

@router.post("", response_model=Evidence)
def record_evidence(evidence: Evidence):
    """Record new evidence item (Stub for Phase 1)."""
    return evidence

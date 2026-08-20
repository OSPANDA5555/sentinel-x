from fastapi import APIRouter
from typing import List
from app.schemas.domain import Finding

router = APIRouter(prefix="/api/findings", tags=["findings"])

@router.get("", response_model=List[Finding])
def list_findings():
    """List investigation findings (Stub for Phase 1)."""
    return []

@router.post("", response_model=Finding)
def create_finding(finding: Finding):
    """Create new finding (Stub for Phase 1)."""
    return finding

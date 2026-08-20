from fastapi import APIRouter
from typing import List
from app.schemas.domain import Event

router = APIRouter(prefix="/api/events", tags=["events"])

@router.get("", response_model=List[Event])
def list_events():
    """List telemetry events (Stub for Phase 1)."""
    return []

@router.post("", response_model=Event)
def ingest_event(event: Event):
    """Ingest single normalized telemetry event (Stub for Phase 1)."""
    return event

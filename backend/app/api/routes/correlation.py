from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any
from pydantic import BaseModel
from app.schemas.domain import Event, Evidence, Indicator
from app.models.db_models import EventModel
from app.core.database import SessionLocal
from app.evidence.extractor import evidence_extractor
from app.evidence.correlation import correlation_engine
from app.evidence.indicators import indicator_extractor
from app.evidence.timeline import timeline_builder, TimelineEntry
from app.evidence.attack_graph import attack_graph_builder, AttackGraphContainer

router = APIRouter(prefix="/api/evidence", tags=["evidence_correlation"])

class ExtractEvidenceRequest(BaseModel):
    investigation_id: str = "default"

class ExtractionResponse(BaseModel):
    total_events: int
    extracted_evidence_count: int
    clusters_count: int
    indicators_count: int

@router.post("/extract", response_model=ExtractionResponse)
def run_evidence_extraction(payload: ExtractEvidenceRequest):
    """Run evidence extraction and correlation on stored events."""
    db = SessionLocal()
    try:
        models = db.query(EventModel).all()
        if not models:
            return ExtractionResponse(
                total_events=0,
                extracted_evidence_count=0,
                clusters_count=0,
                indicators_count=0
            )

        events = []
        for m in models:
            events.append(Event(
                event_id=m.event_id,
                timestamp=m.timestamp,
                source=m.source,
                host=m.host,
                user=m.user,
                source_ip=m.source_ip,
                destination_ip=m.destination_ip,
                event_type=m.event_type,
                action=m.action,
                status=m.status,
                metadata=m.metadata_json or {},
                raw_reference=m.raw_reference
            ))

        evidence_list = evidence_extractor.extract_evidence_batch(events)
        evidence_map = {ev.event_id: ev for ev in evidence_list}

        clusters = correlation_engine.correlate_events(events, evidence_map)
        indicators = indicator_extractor.extract_indicators(events)

        return ExtractionResponse(
            total_events=len(events),
            extracted_evidence_count=len(evidence_list),
            clusters_count=len(clusters),
            indicators_count=len(indicators)
        )
    finally:
        db.close()

@router.get("/timeline/{investigation_id}", response_model=List[TimelineEntry])
def get_timeline(investigation_id: str):
    """Fetch chronological investigation timeline."""
    db = SessionLocal()
    try:
        models = db.query(EventModel).all()
        events = [
            Event(
                event_id=m.event_id,
                timestamp=m.timestamp,
                source=m.source,
                host=m.host,
                user=m.user,
                source_ip=m.source_ip,
                destination_ip=m.destination_ip,
                event_type=m.event_type,
                action=m.action,
                status=m.status,
                metadata=m.metadata_json or {},
                raw_reference=m.raw_reference
            ) for m in models
        ]
        evidence_list = evidence_extractor.extract_evidence_batch(events)
        evidence_map = {ev.event_id: ev for ev in evidence_list}
        return timeline_builder.build_timeline(events, evidence_map)
    finally:
        db.close()

@router.get("/indicators/{investigation_id}", response_model=List[Indicator])
def get_indicators(investigation_id: str):
    """Fetch extracted threat indicators."""
    db = SessionLocal()
    try:
        models = db.query(EventModel).all()
        events = [
            Event(
                event_id=m.event_id,
                timestamp=m.timestamp,
                source=m.source,
                host=m.host,
                user=m.user,
                source_ip=m.source_ip,
                destination_ip=m.destination_ip,
                event_type=m.event_type,
                action=m.action,
                status=m.status,
                metadata=m.metadata_json or {},
                raw_reference=m.raw_reference
            ) for m in models
        ]
        return indicator_extractor.extract_indicators(events)
    finally:
        db.close()

@router.get("/graph/{investigation_id}", response_model=AttackGraphContainer)
def get_attack_graph(investigation_id: str):
    """Fetch attack topology graph nodes and edges."""
    db = SessionLocal()
    try:
        models = db.query(EventModel).all()
        events = [
            Event(
                event_id=m.event_id,
                timestamp=m.timestamp,
                source=m.source,
                host=m.host,
                user=m.user,
                source_ip=m.source_ip,
                destination_ip=m.destination_ip,
                event_type=m.event_type,
                action=m.action,
                status=m.status,
                metadata=m.metadata_json or {},
                raw_reference=m.raw_reference
            ) for m in models
        ]
        evidence_list = evidence_extractor.extract_evidence_batch(events)
        evidence_map = {ev.event_id: ev for ev in evidence_list}
        return attack_graph_builder.build_graph(events, evidence_map)
    finally:
        db.close()

from fastapi import APIRouter, HTTPException, status, Response
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.reporting.generator import incident_report_generator, IncidentReportPayload
from app.reporting.exporter import report_exporter
from app.models.db_models import EventModel
from app.schemas.domain import Event
from app.core.database import SessionLocal

router = APIRouter(prefix="/api/reports", tags=["reports"])

class GenerateReportRequest(BaseModel):
    investigation_id: str = "inv_default"

# In-memory store for generated reports
active_reports: Dict[str, IncidentReportPayload] = {}

@router.post("/generate", response_model=IncidentReportPayload)
def generate_incident_report(payload: GenerateReportRequest):
    """Generate structured, evidence-backed incident report."""
    db = SessionLocal()
    try:
        models = db.query(EventModel).all()
        if not models:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot generate report: No telemetry events available in database."
            )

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

        report = incident_report_generator.generate_report(payload.investigation_id, events)
        active_reports[report.report_id] = report
        active_reports[payload.investigation_id] = report
        return report
    finally:
        db.close()

@router.get("/{report_id}", response_model=IncidentReportPayload)
def get_report(report_id: str):
    """Fetch report by report_id or investigation_id."""
    if report_id not in active_reports:
        # Generate on the fly if not cached yet
        db = SessionLocal()
        try:
            models = db.query(EventModel).all()
            if not models:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found and no events available.")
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
            report = incident_report_generator.generate_report(report_id, events)
            active_reports[report_id] = report
            return report
        finally:
            db.close()
    return active_reports[report_id]

@router.get("/{report_id}/export")
def export_report(report_id: str, format: str = "markdown"):
    """Export report as Markdown text, HTML page, or JSON."""
    report = get_report(report_id)
    if format.lower() == "markdown":
        md_text = report_exporter.export_to_markdown(report)
        return Response(content=md_text, media_type="text/markdown", headers={"Content-Disposition": f"attachment; filename={report.report_id}.md"})
    elif format.lower() == "html":
        html_text = report_exporter.export_to_html(report)
        return Response(content=html_text, media_type="text/html", headers={"Content-Disposition": f"attachment; filename={report.report_id}.html"})
    else:
        return report

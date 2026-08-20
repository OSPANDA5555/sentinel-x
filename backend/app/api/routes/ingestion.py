from fastapi import APIRouter, File, UploadFile, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.ingestion.pipeline import ingestion_pipeline, IngestionResult

MAX_LOG_TEXT_BYTES = 10 * 1024 * 1024   # 10MB max raw log payload
MAX_PCAP_FILE_BYTES = 50 * 1024 * 1024  # 50MB max PCAP upload

router = APIRouter(prefix="/api/ingestion", tags=["ingestion"])

class LogIngestionPayload(BaseModel):
    raw_logs: Optional[str] = Field(None, max_length=MAX_LOG_TEXT_BYTES)
    structured_items: Optional[List[Dict[str, Any]]] = Field(None, max_length=10000)
    log_type: str = "auto"
    default_host: str = "web-server-01"

@router.post("/logs", response_model=IngestionResult)
def ingest_logs(payload: LogIngestionPayload):
    """Ingest raw log text or structured log items through 5-stage pipeline with strict size limits."""
    if payload.raw_logs:
        if len(payload.raw_logs.encode("utf-8")) > MAX_LOG_TEXT_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Log payload exceeds maximum allowed size of {MAX_LOG_TEXT_BYTES // (1024*1024)}MB."
            )
        return ingestion_pipeline.ingest_log_batch(
            raw_logs=payload.raw_logs,
            log_type=payload.log_type,
            default_host=payload.default_host
        )
    elif payload.structured_items:
        return ingestion_pipeline.ingest_log_batch(
            raw_logs=payload.structured_items,
            log_type=payload.log_type,
            default_host=payload.default_host
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payload must contain either 'raw_logs' text or 'structured_items' list."
        )

@router.post("/pcap", response_model=IngestionResult)
async def ingest_pcap(file: UploadFile = File(...), default_host: str = "network-tap-01"):
    """Ingest raw PCAP file via multipart form upload with 50MB file size limit."""
    try:
        contents = await file.read()
        if len(contents) > MAX_PCAP_FILE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Uploaded PCAP file ({len(contents) / (1024*1024):.1f}MB) exceeds 50MB limit."
            )
        if len(contents) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded PCAP file is empty."
            )
        return ingestion_pipeline.ingest_pcap_bytes(contents, default_host=default_host)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed processing PCAP file: {str(e)}"
        )

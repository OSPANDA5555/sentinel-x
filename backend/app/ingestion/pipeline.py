from typing import List, Dict, Any, Union, Tuple
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from app.schemas.domain import Event
from app.models.db_models import EventModel
from app.core.database import SessionLocal
from app.core.logging import logger
from app.ingestion.validator import TelemetryValidator, IngestionValidationError
from app.ingestion.normalizer import TelemetryNormalizer
from app.ingestion.parsers import (
    PCAPParser,
    AuthLogParser,
    SyslogProcessParser,
    DNSLogParser,
    WebLogParser
)

class IngestionResult(BaseModel):
    total_processed: int = 0
    accepted_count: int = 0
    rejected_count: int = 0
    errors: List[Dict[str, Any]] = Field(default_factory=list)
    accepted_event_ids: List[str] = Field(default_factory=list)

class TelemetryIngestionPipeline:
    """5-Stage Ingestion Pipeline: Telemetry -> Parser -> Validator -> Normalizer -> Event Store."""

    def ingest_log_batch(self, raw_logs: Union[str, List[Dict[str, Any]]], log_type: str = "auto", default_host: str = "web-server-01") -> IngestionResult:
        """Ingest raw log strings or dictionaries through the 5-stage pipeline."""
        result = IngestionResult()
        parsed_items: List[Dict[str, Any]] = []

        # STAGE 1 & 2: TELEMETRY INPUT & PARSER SELECTION
        if isinstance(raw_logs, list):
            parsed_items = raw_logs
        elif isinstance(raw_logs, str):
            parsed_items = self._parse_log_text(raw_logs, log_type, default_host)
        else:
            result.errors.append({"error": "Unsupported log input format", "data": str(type(raw_logs))})
            return result

        result.total_processed = len(parsed_items)
        if not parsed_items:
            return result

        # STAGE 3 & 4: VALIDATOR & NORMALIZER
        normalized_events: List[Event] = []
        for idx, item in enumerate(parsed_items):
            try:
                # Validator + Normalizer
                event = TelemetryNormalizer.normalize(item)
                normalized_events.append(event)
                result.accepted_count += 1
                result.accepted_event_ids.append(event.event_id)
            except IngestionValidationError as val_err:
                result.rejected_count += 1
                result.errors.append({
                    "item_index": idx,
                    "reason": val_err.message,
                    "field": val_err.field,
                    "raw_reference": item.get("raw_reference") if isinstance(item, dict) else str(item)[:100]
                })
                logger.warning(f"INGESTION REJECTION: {val_err.message}")
            except Exception as e:
                result.rejected_count += 1
                result.errors.append({
                    "item_index": idx,
                    "reason": f"Unexpected normalization error: {str(e)}",
                    "raw_reference": item.get("raw_reference") if isinstance(item, dict) else str(item)[:100]
                })
                logger.error(f"INGESTION ERROR: {str(e)}")

        # STAGE 5: EVENT STORE INGESTION
        if normalized_events:
            self._save_to_event_store(normalized_events)

        return result

    def ingest_pcap_bytes(self, pcap_bytes: bytes, default_host: str = "network-tap-01") -> IngestionResult:
        """Ingest raw PCAP file bytes through safe offline parser and pipeline."""
        result = IngestionResult()
        try:
            parsed_packets = PCAPParser.parse_pcap_bytes(pcap_bytes, default_host=default_host)
            return self.ingest_log_batch(parsed_packets, log_type="pcap", default_host=default_host)
        except IngestionValidationError as val_err:
            result.rejected_count += 1
            result.errors.append({"reason": val_err.message})
            return result
        except Exception as e:
            result.rejected_count += 1
            result.errors.append({"reason": f"PCAP parsing failed: {str(e)}"})
            return result

    def _parse_log_text(self, text: str, log_type: str, default_host: str) -> List[Dict[str, Any]]:
        """Select appropriate parser for text lines."""
        text_lower = text.lower()
        
        if log_type == "auth" or "sshd" in text_lower or "sudo:" in text_lower:
            return AuthLogParser.parse_batch(text, default_host=default_host)
        elif log_type == "dns" or "zeek_dns" in text_lower or "query:" in text_lower:
            return DNSLogParser.parse_batch(text, default_host=default_host)
        elif log_type == "web" or "http/" in text_lower or "get /" in text_lower or "post /" in text_lower:
            return WebLogParser.parse_batch(text, default_host=default_host)
        elif log_type == "process" or "execve" in text_lower or "systemd" in text_lower:
            return SyslogProcessParser.parse_batch(text, default_host=default_host)
        else:
            # Multi-format fallback parser attempt
            results = []
            for line in text.splitlines():
                if not line.strip():
                    continue
                # Try Auth -> Web -> DNS -> Process
                for parser_cls in (AuthLogParser, WebLogParser, DNSLogParser, SyslogProcessParser):
                    try:
                        parsed = parser_cls.parse_line(line, default_host=default_host)
                        results.append(parsed)
                        break
                    except Exception:
                        continue
            return results

    def _save_to_event_store(self, events: List[Event]) -> None:
        """Persist normalized Event objects into PostgreSQL database event store."""
        db = SessionLocal()
        try:
            db_models = []
            for e in events:
                model = EventModel(
                    event_id=e.event_id,
                    timestamp=e.timestamp,
                    source=e.source,
                    host=e.host,
                    user=e.user,
                    source_ip=e.source_ip,
                    destination_ip=e.destination_ip,
                    event_type=e.event_type,
                    action=e.action,
                    status=e.status,
                    metadata_json=e.metadata,
                    raw_reference=e.raw_reference
                )
                db_models.append(model)
            db.bulk_save_objects(db_models)
            db.commit()
            logger.info(f"Ingestion pipeline successfully persisted {len(events)} events to Event Store.")
        except Exception as e:
            db.rollback()
            logger.error(f"Event Store persistence failure: {str(e)}")
            raise e
        finally:
            db.close()

ingestion_pipeline = TelemetryIngestionPipeline()

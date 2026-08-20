from app.schemas.domain import Event
from app.ingestion.validator import TelemetryValidator, IngestionValidationError
from typing import Dict, Any
import uuid

class TelemetryNormalizer:
    """Transforms validated raw telemetry inputs into normalized Event domain objects with full provenance."""

    @staticmethod
    def normalize(parsed_data: Dict[str, Any]) -> Event:
        """Validate and map parsed telemetry dict to normalized Event schema."""
        # 1. Run validator
        validated = TelemetryValidator.validate_parsed_dict(parsed_data)

        # 2. Instantiate Event schema preserving raw_reference for provenance
        event = Event(
            event_id=str(uuid.uuid4()),
            timestamp=validated["timestamp"],
            source=validated["source"],
            host=validated["host"],
            user=validated["user"],
            source_ip=validated["source_ip"],
            destination_ip=validated["destination_ip"],
            event_type=validated["event_type"],
            action=validated["action"],
            status=validated["status"],
            metadata=validated["metadata"],
            raw_reference=validated["raw_reference"]
        )
        return event

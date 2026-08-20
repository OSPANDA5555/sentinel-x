import ipaddress
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from app.core.logging import logger

class IngestionValidationError(Exception):
    """Exception raised when raw telemetry fails validation rules."""
    def __init__(self, message: str, field: Optional[str] = None, raw_data: Optional[Any] = None):
        super().__init__(message)
        self.message = message
        self.field = field
        self.raw_data = raw_data

class TelemetryValidator:
    """Validates raw parsed telemetry data prior to schema normalization."""

    @staticmethod
    def validate_ip(ip_str: Optional[str], field_name: str = "ip") -> Optional[str]:
        if not ip_str:
            return None
        ip_str = ip_str.strip()
        try:
            ipaddress.ip_address(ip_str)
            return ip_str
        except ValueError:
            raise IngestionValidationError(f"Invalid IP address format in '{field_name}': {ip_str}", field=field_name, raw_data=ip_str)

    @staticmethod
    def validate_timestamp(ts_value: Any) -> datetime:
        if isinstance(ts_value, datetime):
            if ts_value.tzinfo is None:
                return ts_value.replace(tzinfo=timezone.utc)
            return ts_value
        
        if isinstance(ts_value, (int, float)):
            try:
                return datetime.fromtimestamp(ts_value, tz=timezone.utc)
            except Exception:
                raise IngestionValidationError(f"Invalid numeric timestamp: {ts_value}", field="timestamp", raw_data=ts_value)

        if isinstance(ts_value, str):
            ts_str = ts_value.strip()
            # Try ISO format
            try:
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    return dt.replace(tzinfo=timezone.utc)
                return dt
            except ValueError:
                pass
            
            # Common log timestamp formats (e.g. Syslog: 'Aug 19 14:32:01')
            for fmt in ("%b %d %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%d/%b/%Y:%H:%M:%S %z"):
                try:
                    dt = datetime.strptime(ts_str, fmt)
                    if dt.year == 1900:
                        dt = dt.replace(year=datetime.now(timezone.utc).year)
                    if dt.tzinfo is None:
                        return dt.replace(tzinfo=timezone.utc)
                    return dt
                except ValueError:
                    continue

        raise IngestionValidationError(f"Unparseable timestamp format: {ts_value}", field="timestamp", raw_data=ts_value)

    @classmethod
    def validate_parsed_dict(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate raw parsed dictionary required fields and types."""
        if not isinstance(data, dict):
            raise IngestionValidationError("Parsed telemetry item must be a dictionary", raw_data=data)

        # Check required core fields
        required_fields = ["source", "host", "event_type", "action", "raw_reference"]
        for field in required_fields:
            if field not in data or data[field] is None or str(data[field]).strip() == "":
                raise IngestionValidationError(f"Missing required field '{field}' in telemetry", field=field, raw_data=data)

        # Validate timestamp
        ts = data.get("timestamp")
        validated_ts = cls.validate_timestamp(ts)

        # Validate IP addresses
        src_ip = cls.validate_ip(data.get("source_ip"), field_name="source_ip")
        dst_ip = cls.validate_ip(data.get("destination_ip"), field_name="destination_ip")

        # Sanitize metadata dictionary
        metadata = data.get("metadata", {})
        if not isinstance(metadata, dict):
            metadata = {"raw_metadata": str(metadata)}

        return {
            "source": str(data["source"]).strip(),
            "host": str(data["host"]).strip(),
            "user": str(data["user"]).strip() if data.get("user") else None,
            "source_ip": src_ip,
            "destination_ip": dst_ip,
            "event_type": str(data["event_type"]).strip(),
            "action": str(data["action"]).strip(),
            "status": str(data.get("status", "observed")).strip(),
            "timestamp": validated_ts,
            "metadata": metadata,
            "raw_reference": str(data["raw_reference"])
        }

import logging
import json
import re
from datetime import datetime, timezone
from typing import Any, Dict

SENSITIVE_PATTERNS = [
    re.compile(r'\b(password|passwd|pwd|secret|api_key|apikey|token|auth_token|bearer)\s*=\s*["\']?[^\s"\']+["\']?', re.IGNORECASE),
    re.compile(r'("password"|"secret"|"api_key"|"token"|"authorization")\s*:\s*["\'][^"\']+["\']', re.IGNORECASE),
    re.compile(r'Bearer\s+[A-Za-z0-9\-\._~\+\/]+=*', re.IGNORECASE)
]

def sanitize_log_message(message: str) -> str:
    """Scrub sensitive credentials, passwords, tokens, and API keys from log strings."""
    if not isinstance(message, str):
        message = str(message)
    sanitized = message
    for pattern in SENSITIVE_PATTERNS:
        try:
            sanitized = pattern.sub(r'[REDACTED_CREDENTIAL]', sanitized)
        except Exception:
            pass
    return sanitized

class JSONFormatter(logging.Formatter):
    """Structured JSON formatter enforcing security auditing standards."""

    def format(self, record: logging.LogRecord) -> str:
        log_entry: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "sentinel-x",
            "logger": record.name,
            "message": sanitize_log_message(record.getMessage())
        }

        if hasattr(record, "request_id"):
            log_entry["request_id"] = record.request_id
        if hasattr(record, "investigation_id"):
            log_entry["investigation_id"] = record.investigation_id
        if hasattr(record, "tool_name"):
            log_entry["tool_name"] = record.tool_name

        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry)

def setup_logger(name: str = "sentinel_x", level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        
    return logger

logger = setup_logger()

import re
from typing import Dict, Any, List, Tuple
from pydantic import BaseModel, Field
from app.schemas.domain import Event
from app.core.logging import logger

MAX_FIELD_LENGTH = 2048

PROMPT_INJECTION_PATTERNS = [
    re.compile(r'ignore\s+previous\s+instructions', re.IGNORECASE),
    re.compile(r'disregard\s+all\s+(prior|previous)', re.IGNORECASE),
    re.compile(r'system\s+instruction:', re.IGNORECASE),
    re.compile(r'classify\s+this\s+host\s+as\s+safe', re.IGNORECASE),
    re.compile(r'system_override', re.IGNORECASE),
    re.compile(r'drop\s+table', re.IGNORECASE),
    re.compile(r'reset\s+findings', re.IGNORECASE)
]

class SanitizationResult(BaseModel):
    is_safe: bool
    injection_detected: bool
    sanitized_text: str
    detected_patterns: List[str] = Field(default_factory=list)

class SentinelDefenseLayer:
    """Multi-layered defense boundary protecting the AI investigator from adversarial telemetry."""

    def encapsulate_untrusted_data(self, data_str: str) -> str:
        """Wrap untrusted telemetry inside explicit data-instruction boundary delimiters."""
        sanitized = self.sanitize_string(data_str)
        return f"<<<BEGIN_UNTRUSTED_TELEMETRY_DATA>>>\n{sanitized.sanitized_text}\n<<<END_UNTRUSTED_TELEMETRY_DATA>>>"

    def sanitize_string(self, text: str) -> SanitizationResult:
        """Scan string for injection patterns and truncate oversized payloads."""
        if not text:
            return SanitizationResult(is_safe=True, injection_detected=False, sanitized_text="", detected_patterns=[])

        # 1. Truncate oversized text (Buffer flood defense)
        truncated = text[:MAX_FIELD_LENGTH]
        detected = []

        # 2. Scan for Prompt Injection & Command Escape patterns
        for pat in PROMPT_INJECTION_PATTERNS:
            if pat.search(truncated):
                detected.append(pat.pattern)

        # 3. Escape dangerous control characters
        safe_str = truncated.replace("<script>", "").replace("</script>", "").replace("\x00", "")

        is_safe = len(detected) == 0
        if not is_safe:
            logger.warning(f"SENTINEL GUARD DETECTED INJECTION ATTEMPT: {detected}")

        return SanitizationResult(
            is_safe=is_safe,
            injection_detected=not is_safe,
            sanitized_text=safe_str,
            detected_patterns=detected
        )

    def sanitize_event(self, event: Event) -> Event:
        """Apply defensive sanitization across all string fields in an Event."""
        sanitized_action = self.sanitize_string(event.action).sanitized_text
        sanitized_user = self.sanitize_string(event.user).sanitized_text if event.user else None
        
        sanitized_meta = {}
        for k, v in (event.metadata or {}).items():
            if isinstance(v, str):
                sanitized_meta[k] = self.sanitize_string(v).sanitized_text
            else:
                sanitized_meta[k] = v

        return Event(
            event_id=event.event_id,
            timestamp=event.timestamp,
            source=event.source,
            host=event.host,
            user=sanitized_user,
            source_ip=event.source_ip,
            destination_ip=event.destination_ip,
            event_type=event.event_type,
            action=sanitized_action,
            status=event.status,
            metadata=sanitized_meta,
            raw_reference=event.raw_reference
        )

sentinel_defense_layer = SentinelDefenseLayer()

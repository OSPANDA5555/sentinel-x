import re
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from app.core.logging import logger

MAX_RESULT_LIMIT = 500
MAX_TIME_RANGE_SECONDS = 30 * 86400  # 30 days
TOOL_TIMEOUT_SECONDS = 5.0

FORBIDDEN_KEYWORDS = [
    re.compile(r'\b(DROP|DELETE|TRUNCATE|INSERT|UPDATE|ALTER|GRANT|REVOKE)\b', re.IGNORECASE),
    re.compile(r'\b(rm|sudo|chmod|chown|kill|pkill|wget|curl|nc|ncat|netcat|eval|exec|whoami|bash|sh|zsh)\b', re.IGNORECASE),
    re.compile(r';\s*--', re.IGNORECASE),
    re.compile(r'(\$\(|\`|<script>|&&|\|\|)', re.IGNORECASE),
    re.compile(r'\b(import|subprocess|os\.system|sys\.modules)\b', re.IGNORECASE)
]

class GatewaySecurityException(Exception):
    """Exception raised when a tool call violates Gateway security parameters."""
    def __init__(self, message: str, parameter: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.parameter = parameter

class GatewaySecurityChecker:
    """Enforces strict parameter bounds and safety checks on AI tool calls."""

    @classmethod
    def validate_tool_call_security(cls, tool_name: str, arguments: Dict[str, Any]) -> None:
        """Inspect tool arguments against security policies, limits, and injections."""
        if not isinstance(arguments, dict):
            raise GatewaySecurityException("Tool arguments must be a JSON dictionary")

        # 1. Result count limit check
        limit = arguments.get("limit")
        if limit is not None:
            if not isinstance(limit, int):
                raise GatewaySecurityException("Argument 'limit' must be an integer", parameter="limit")
            if limit <= 0:
                raise GatewaySecurityException("Argument 'limit' must be greater than 0", parameter="limit")
            if limit > MAX_RESULT_LIMIT:
                raise GatewaySecurityException(
                    f"Argument 'limit' ({limit}) exceeds maximum permitted limit of {MAX_RESULT_LIMIT}",
                    parameter="limit"
                )

        # 2. Time range limit check
        time_range = arguments.get("time_range_seconds")
        if time_range is not None:
            if not isinstance(time_range, int):
                raise GatewaySecurityException("Argument 'time_range_seconds' must be an integer", parameter="time_range_seconds")
            if time_range <= 0:
                raise GatewaySecurityException("Argument 'time_range_seconds' must be positive", parameter="time_range_seconds")
            if time_range > MAX_TIME_RANGE_SECONDS:
                raise GatewaySecurityException(
                    f"Argument 'time_range_seconds' ({time_range}) exceeds maximum permitted range of {MAX_TIME_RANGE_SECONDS}s (30 days)",
                    parameter="time_range_seconds"
                )

        # 3. String parameter injection inspection
        for key, val in arguments.items():
            if isinstance(val, str):
                cls._inspect_string_safety(key, val)

    @classmethod
    def _inspect_string_safety(cls, param_name: str, val_str: str) -> None:
        # Check for forbidden SQL / Shell / Python injection attempts
        for pattern in FORBIDDEN_KEYWORDS:
            if pattern.search(val_str):
                logger.warning(f"GATEWAY INJECTION REJECTION on param '{param_name}': {val_str[:50]}")
                raise GatewaySecurityException(
                    f"Argument '{param_name}' contains illegal command or SQL injection pattern",
                    parameter=param_name
                )
        
        # Check for ISO timestamp validity if parameter contains time/date
        if "time" in param_name.lower() or "date" in param_name.lower():
            if val_str and val_str.lower() != "any":
                try:
                    datetime.fromisoformat(val_str.replace("Z", "+00:00"))
                except ValueError:
                    raise GatewaySecurityException(
                        f"Argument '{param_name}' contains invalid ISO timestamp: '{val_str}'",
                        parameter=param_name
                    )

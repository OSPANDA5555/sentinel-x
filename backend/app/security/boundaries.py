from typing import Dict, Any
import re

FORBIDDEN_PATTERNS = [
    re.compile(r'\b(rm|sudo|chmod|chown|kill|pkill|wget|curl|nc|ncat|netcat|eval|exec)\b', re.IGNORECASE),
    re.compile(r'DROP\s+TABLE|DELETE\s+FROM|TRUNCATE|INSERT\s+INTO|UPDATE\s+.*SET', re.IGNORECASE),
    re.compile(r';\s*--', re.IGNORECASE),
    re.compile(r'\b(system|popen|subprocess)\b', re.IGNORECASE)
]

class SecurityBoundaryEnforcer:
    """Enforces absolute security boundary constraints on AI inputs and payloads."""

    @staticmethod
    def inspect_payload_safety(payload_str: str) -> bool:
        """Scan string payload for attempts to execute commands or SQL injection."""
        for pattern in FORBIDDEN_PATTERNS:
            if pattern.search(payload_str):
                return False
        return True

    @staticmethod
    def assert_read_only_query(sql_query: str) -> None:
        """Assert that a database query is strictly SELECT-based."""
        cleaned = sql_query.strip().upper()
        if not cleaned.startswith("SELECT") and not cleaned.startswith("WITH"):
            raise PermissionError("Only SELECT and WITH query statements are allowed by security boundary.")

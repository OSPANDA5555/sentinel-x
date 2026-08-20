import time
from typing import Dict, List
from collections import defaultdict

MAX_CALLS_PER_MINUTE = 30
WINDOW_SECONDS = 60.0

class RateLimitExceededException(Exception):
    """Exception raised when an investigation context exceeds tool request rate limit."""
    def __init__(self, message: str, investigation_id: str, current_count: int):
        super().__init__(message)
        self.message = message
        self.investigation_id = investigation_id
        self.current_count = current_count

from typing import Dict, List, Optional

class SlidingWindowRateLimiter:
    """In-memory sliding window rate limiter per investigation ID."""

    def __init__(self, max_calls: int = MAX_CALLS_PER_MINUTE, window_seconds: float = WINDOW_SECONDS):
        self.max_calls = max_calls
        self.window_seconds = window_seconds
        self._history: Dict[str, List[float]] = defaultdict(list)

    def check_and_record(self, investigation_id: str) -> None:
        """Check if investigation_id has exceeded rate limit; record timestamp if permitted."""
        now = time.time()
        cutoff = now - self.window_seconds
        
        # Clean timestamps older than cutoff window
        timestamps = [ts for ts in self._history[investigation_id] if ts > cutoff]
        self._history[investigation_id] = timestamps

        if len(timestamps) >= self.max_calls:
            raise RateLimitExceededException(
                f"Rate limit exceeded for investigation '{investigation_id}': "
                f"Maximum {self.max_calls} tool calls per minute permitted.",
                investigation_id=investigation_id,
                current_count=len(timestamps)
            )

        timestamps.append(now)

    def reset(self, investigation_id: Optional[str] = None) -> None:
        """Reset rate limiter state (useful for test isolation)."""
        if investigation_id:
            self._history.pop(investigation_id, None)
        else:
            self._history.clear()

# Global rate limiter instance
gateway_rate_limiter = SlidingWindowRateLimiter()

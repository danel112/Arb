import time
from typing import Dict
from logger.logger import get_logger

log = get_logger("circuit")


class CircuitBreaker:
    def __init__(self, fail_threshold: int = 5, reset_timeout: float = 60.0):
        self.fail_threshold = fail_threshold
        self.reset_timeout = reset_timeout
        self.fail_counts: Dict[str, int] = {}
        self.tripped_at: Dict[str, float] = {}

    def record_success(self, key: str = "global"):
        self.fail_counts[key] = 0
        if key in self.tripped_at:
            del self.tripped_at[key]

    def record_failure(self, key: str = "global"):
        self.fail_counts[key] = self.fail_counts.get(key, 0) + 1
        if self.fail_counts[key] >= self.fail_threshold:
            self.tripped_at[key] = time.time()
            log.warning("Circuit tripped for %s", key)

    def is_tripped(self, key: str = "global") -> bool:
        t = self.tripped_at.get(key)
        if not t:
            return False
        if time.time() - t > self.reset_timeout:
            # automatic reset
            self.fail_counts[key] = 0
            del self.tripped_at[key]
            log.info("Circuit reset for %s", key)
            return False
        return True

import asyncio
import random
import functools
from typing import Callable


def async_retry(retries: int = 5, backoff_base: float = 0.1, backoff_factor: float = 2.0, jitter: float = 0.1):
    def decorator(func: Callable):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            attempt = 0
            while True:
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    attempt += 1
                    if attempt > retries:
                        raise
                    sleep = backoff_base * (backoff_factor ** (attempt - 1))
                    sleep = sleep * (1 + random.uniform(-jitter, jitter))
                    await asyncio.sleep(sleep)
        return wrapper
    return decorator

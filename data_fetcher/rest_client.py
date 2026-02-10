import aiohttp
import asyncio
from typing import Optional

from net.rate_limiter import TokenBucket
from utils.retry import async_retry
from logger.logger import get_logger

log = get_logger("rest_client")


class BaseRESTClient:
    def __init__(self, base_url: str = None, rate_limit_per_min: int = 60, session: Optional[aiohttp.ClientSession] = None):
        self.base_url = base_url
        self.rate_limiter = TokenBucket(rate_limit_per_min / 60.0, rate_limit_per_min)
        self.session = session or aiohttp.ClientSession()

    async def close(self):
        await self.session.close()

    @async_retry(retries=3, backoff_base=0.1)
    async def _get(self, path: str, params: dict = None):
        await self.rate_limiter.consume(1)
        url = self.base_url + path if self.base_url else path
        async with self.session.get(url, params=params, timeout=10) as resp:
            text = await resp.text()
            if resp.status >= 500:
                log.warning("Server error %s %s", resp.status, text)
                resp.raise_for_status()
            if resp.status >= 400:
                # client errors might be returned as well
                log.error("Client error %s %s", resp.status, text)
            return await resp.json()

    @async_retry(retries=3, backoff_base=0.1)
    async def _post(self, path: str, json: dict = None):
        await self.rate_limiter.consume(1)
        url = self.base_url + path if self.base_url else path
        async with self.session.post(url, json=json, timeout=10) as resp:
            text = await resp.text()
            if resp.status >= 500:
                log.warning("Server error %s %s", resp.status, text)
                resp.raise_for_status()
            if resp.status >= 400:
                log.error("Client error %s %s", resp.status, text)
            return await resp.json()

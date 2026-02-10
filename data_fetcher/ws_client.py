import asyncio
import websockets
from typing import Callable, Optional
from logger.logger import get_logger

log = get_logger("ws_client")


class ReconnectingWebSocket:
    def __init__(self, url: str, message_handler: Callable[[str], None], reconnect_delay: float = 1.0):
        self.url = url
        self.message_handler = message_handler
        self.reconnect_delay = reconnect_delay
        self._task: Optional[asyncio.Task] = None
        self._running = False

    async def _run(self):
        while self._running:
            try:
                async with websockets.connect(self.url) as ws:
                    log.info("WS connected %s", self.url)
                    async for msg in ws:
                        try:
                            await self.message_handler(msg)
                        except Exception:
                            log.exception("Message handler error")
            except Exception:
                log.exception("WS connection failed, will reconnect in %.2fs", self.reconnect_delay)
            await asyncio.sleep(self.reconnect_delay)

    def start(self):
        self._running = True
        self._task = asyncio.create_task(self._run())

    async def stop(self):
        self._running = False
        if self._task:
            await self._task

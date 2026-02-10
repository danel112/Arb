import asyncio
import random
from typing import Dict, Any

from ..config.config import cfg
from ..logger.logger import get_logger

log = get_logger("kalshi")


class KalshiClient:
    def __init__(self, simulation: bool = True):
        self.simulation = simulation

    async def get_price(self) -> Dict[str, float]:
        if self.simulation:
            base = 0.5 + (random.random() - 0.5) * 0.02
            # add a tiny lag/offset to simulate differences
            offset = (random.random() - 0.5) * 0.003
            p_yes = round(max(0.0, min(1.0, base + offset)), 6)
            return {"yes": p_yes, "no": round(1 - p_yes, 6)}

        await asyncio.sleep(0.01)
        log.warning("Kalshi real API call not implemented")
        return {"yes": 0.5, "no": 0.5}

    async def get_orderbook(self) -> Dict[str, Any]:
        if self.simulation:
            return {"bids": [[0.49, 8], [0.48, 15]], "asks": [[0.51, 8], [0.52, 15]]}
        await asyncio.sleep(0.01)
        return {"bids": [], "asks": []}

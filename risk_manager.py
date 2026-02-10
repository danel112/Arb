from typing import Dict

from config.config import cfg
from logger.logger import get_logger

log = get_logger("risk")


class RiskManager:
    def __init__(self, config=cfg):
        self.config = config
        self.positions = {"poly": 0.0, "kal": 0.0}

    def check_position_limit(self, size: float) -> bool:
        if abs(size) > self.config.max_position_size:
            log.warning("Requested size %.4f exceeds max position %.4f", size, self.config.max_position_size)
            return False
        return True

    async def check_liquidity(self, orderbook_poly: Dict, orderbook_kal: Dict, size: float) -> bool:
        # Very simple depth check: ensure top levels have enough quantity
        bids_poly = orderbook_poly.get("bids", [])
        asks_kal = orderbook_kal.get("asks", [])
        depth_ok = False
        if bids_poly and asks_kal:
            qty_bids = sum([lvl[1] for lvl in bids_poly[:3]])
            qty_asks = sum([lvl[1] for lvl in asks_kal[:3]])
            depth_ok = qty_bids >= size and qty_asks >= size
        if not depth_ok:
            log.warning("Insufficient depth: qty_bids=%s qty_asks=%s for size=%.4f",
                        'N/A' if not bids_poly else qty_bids,
                        'N/A' if not asks_kal else qty_asks,
                        size)
        return depth_ok

    def emergency_stop(self) -> bool:
        # Placeholder: could check drawdown, PnL, connectivity
        return False

import asyncio
import random
from typing import Dict

from logger.logger import get_logger
from config.config import cfg
from ledger.ledger import Ledger

log = get_logger("exec")


class ExecutionEngine:
    def __init__(self, config=cfg, ledger: Ledger = None):
        self.config = config
        self.ledger = ledger or Ledger()

    async def place_order(self, exchange: str, side: str, price: float, size: float, timeout: float = None) -> Dict:
        timeout = timeout or self.config.order_timeout
        # Simulation: random partial fill
        await asyncio.sleep(random.random() * 0.05)
        filled = 0.0
        elapsed = 0.0
        step = 0
        while elapsed < timeout and filled < size:
            await asyncio.sleep(0.03)
            increment = min(size - filled, max(0.0, random.random() * size * 0.6))
            filled += increment
            elapsed += 0.03
            step += 1
            if step > 40:
                break
        status = "filled" if abs(filled - size) < 1e-6 else "partial"
        log.info("Order %s %s price=%.6f size=%.4f filled=%.4f status=%s", exchange, side, price, size, filled, status)
        # record in ledger
        try:
            self.ledger.record_trade(exchange, side, price, size, filled, status)
        except Exception:
            log.exception("Failed to write trade to ledger")
        return {"exchange": exchange, "side": side, "price": price, "requested": size, "filled": filled, "status": status}

    async def execute_pair(self, orders: list, timeout: float = None) -> Dict:
        # orders: [{'exchange': 'poly', 'side': 'buy', 'price':..., 'size':...}, ...]
        tasks = [self.place_order(o['exchange'], o['side'], o['price'], o['size'], timeout) for o in orders]
        results = await asyncio.gather(*tasks)

        res_map = {r['exchange']: r for r in results}

        # If partial fills occurred, attempt immediate hedging to neutralize exposure
        for r in results:
            if r['status'] == 'partial' and r['filled'] > 0:
                # determine counterparty exchange
                other = None
                for o in orders:
                    if o['exchange'] != r['exchange']:
                        other = o
                        break
                if other:
                    # place hedge on other exchange for amount = filled
                    hedge_side = 'buy'  # in this binary market both sides are buys for the position
                    hedge_price = other['price']
                    hedge_size = r['filled']
                    log.info("Partial fill detected on %s; hedging %.4f on %s", r['exchange'], hedge_size, other['exchange'])
                    hedge_res = await self.place_order(other['exchange'], hedge_side, hedge_price, hedge_size, timeout)
                    res_map[f"hedge_{other['exchange']}"] = hedge_res

        return res_map

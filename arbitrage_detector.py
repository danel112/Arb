import asyncio
from typing import Tuple

from config.config import cfg
from data_fetcher import PolymarketClient, KalshiClient
from logger.logger import get_logger

log = get_logger("detector")


class ArbitrageDetector:
    def __init__(self, config=cfg):
        self.config = config
        self.poly = PolymarketClient(simulation=config.simulation)
        self.kal = KalshiClient(simulation=config.simulation)

    async def sample_prices(self) -> Tuple[dict, dict]:
        p1 = await self.poly.get_price()
        p2 = await self.kal.get_price()
        return p1, p2

    def compute_edges(self, p_poly: dict, p_kal: dict) -> dict:
        # fees applied as fractional multipliers (taker fees)
        fp = self.config.polymarket.taker_fee
        fk = self.config.kalshi.taker_fee

        # Two possible arbitrage directions:
        # 1) Buy NO on Kalshi (implied = 1 - yes_kal) and Buy YES on Polymarket
        #    Need: price_yes_poly + price_no_kal + fees < 1
        yes_poly = p_poly["yes"]
        no_kal = p_kal["no"]
        edge_a = 1.0 - (yes_poly * (1 + fp) + no_kal * (1 + fk))

        # 2) Opposite side
        yes_kal = p_kal["yes"]
        no_poly = p_poly["no"]
        edge_b = 1.0 - (yes_kal * (1 + fk) + no_poly * (1 + fp))

        return {"poly_yes_kal_no": edge_a, "kal_yes_poly_no": edge_b}

    async def find_opportunity(self):
        p_poly, p_kal = await self.sample_prices()
        edges = self.compute_edges(p_poly, p_kal)
        best = max(edges.items(), key=lambda x: x[1])
        name, edge = best
        if edge >= self.config.min_spread:
            log.info("Arb opportunity %s edge=%.6f", name, edge)
            return {"direction": name, "edge": edge, "prices": (p_poly, p_kal)}
        return None

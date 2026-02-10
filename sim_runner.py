import asyncio
import random
from arbitrage_detector import ArbitrageDetector
from execution_engine import ExecutionEngine
from risk_manager import RiskManager
from ledger.ledger import Ledger
from config.config import cfg
from logger.logger import get_logger

log = get_logger('sim')


async def run_sim(iterations: int = 100, seed: int = 42):
    random.seed(seed)
    detector = ArbitrageDetector()
    ledger = Ledger('sim_ledger.db')
    exec_engine = ExecutionEngine(ledger=ledger)
    risk = RiskManager()

    for i in range(iterations):
        opp = await detector.find_opportunity()
        if opp:
            direction = opp['direction']
            p_poly, p_kal = opp['prices']
            size = min(cfg.max_position_size, 0.1)

            ob_poly = await detector.poly.get_orderbook()
            ob_kal = await detector.kal.get_orderbook()
            liquidity_ok = await risk.check_liquidity(ob_poly, ob_kal, size)
            if not liquidity_ok:
                continue

            if direction == 'poly_yes_kal_no':
                orders = [
                    {'exchange': 'poly', 'side': 'buy', 'price': p_poly['yes'], 'size': size},
                    {'exchange': 'kal', 'side': 'buy', 'price': p_kal['no'], 'size': size},
                ]
            else:
                orders = [
                    {'exchange': 'kal', 'side': 'buy', 'price': p_kal['yes'], 'size': size},
                    {'exchange': 'poly', 'side': 'buy', 'price': p_poly['no'], 'size': size},
                ]

            await exec_engine.execute_pair(orders)

    trades = ledger.all_trades()
    log.info("Sim completed. Trades: %d", len(trades))
    log.info("Simple PnL proxy: %.6f", ledger.pnl())


def main():
    asyncio.run(run_sim())


if __name__ == '__main__':
    main()

import asyncio
from logger.logger import get_logger
from config.config import cfg
from arbitrage_detector import ArbitrageDetector
from risk_manager import RiskManager
from order_manager import OrderManager
from metrics.metrics import start_metrics_server

log = get_logger("main")


async def run_loop():
    detector = ArbitrageDetector()
    risk = RiskManager()
    order_mgr = OrderManager()

    # start metrics HTTP endpoint
    start_metrics_server(port=8000)

    while True:
        try:
            opp = await detector.find_opportunity()
            if opp:
                direction = opp['direction']
                p_poly, p_kal = opp['prices']
                size = min(cfg.max_position_size, 0.1)

                ob_poly = await detector.poly.get_orderbook()
                ob_kal = await detector.kal.get_orderbook()
                liquidity_ok = await risk.check_liquidity(ob_poly, ob_kal, size)
                if not liquidity_ok:
                    await asyncio.sleep(cfg.poll_interval)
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

                results = await order_mgr.execute_atomic_pair(orders)
                log.info("Execution results: %s", results)

            await asyncio.sleep(cfg.poll_interval)
        except Exception as e:
            log.exception("Main loop error: %s", e)
            await asyncio.sleep(1.0)


def main():
    asyncio.run(run_loop())


if __name__ == '__main__':
    main()

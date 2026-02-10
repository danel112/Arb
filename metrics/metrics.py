from prometheus_client import Counter, Gauge, start_http_server
from logger.logger import get_logger

log = get_logger("metrics")

# Define metrics
arb_opportunities = Counter("arb_opportunities_total", "Total arb opportunities detected")
orders_executed = Counter("orders_executed_total", "Total orders executed")
partial_fills = Counter("partial_fills_total", "Total partial fills observed")
current_open_positions = Gauge("current_open_positions", "Current open positions (proxy)")


def start_metrics_server(port: int = 8000):
    try:
        start_http_server(port)
        log.info("Prometheus metrics server started on :%d", port)
    except Exception:
        log.exception("Failed to start metrics server")

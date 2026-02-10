import asyncio
from typing import List, Dict
from logger.logger import get_logger
from circuit_breaker import CircuitBreaker
from metrics.metrics import arb_opportunities, orders_executed, partial_fills
from execution_engine import ExecutionEngine

log = get_logger("order_manager")


class OrderManager:
    def __init__(self, exec_engine: ExecutionEngine = None, circuit: CircuitBreaker = None):
        self.exec_engine = exec_engine or ExecutionEngine()
        self.circuit = circuit or CircuitBreaker()

    async def execute_atomic_pair(self, orders: List[Dict], timeout: float = None) -> Dict:
        # High-level orchestration: check circuit, then execute pair via exec engine
        key = "atomic_pair"
        if self.circuit.is_tripped(key):
            log.warning("Circuit is tripped, refusing to execute")
            return {"error": "circuit_tripped"}

        try:
            arb_opportunities.inc()
            res = await self.exec_engine.execute_pair(orders, timeout)
            orders_executed.inc(len(orders))

            # count partials
            for k, v in res.items():
                if isinstance(v, dict) and v.get('status') == 'partial':
                    partial_fills.inc()

            self.circuit.record_success(key)
            return res
        except Exception:
            log.exception("Execution failed")
            self.circuit.record_failure(key)
            raise

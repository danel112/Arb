import sqlite3
import time
from typing import Optional, List, Dict

DB_PATH = "arb_ledger.db"


class Ledger:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._conn() as c:
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts REAL,
                    exchange TEXT,
                    side TEXT,
                    price REAL,
                    size REAL,
                    filled REAL,
                    status TEXT
                )
                """
            )

    def record_trade(self, exchange: str, side: str, price: float, size: float, filled: float, status: str):
        ts = time.time()
        with self._conn() as c:
            c.execute(
                "INSERT INTO trades (ts, exchange, side, price, size, filled, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (ts, exchange, side, price, size, filled, status),
            )

    def all_trades(self) -> List[Dict]:
        with self._conn() as c:
            rows = c.execute("SELECT id, ts, exchange, side, price, size, filled, status FROM trades ORDER BY id").fetchall()
        return [
            {
                "id": r[0],
                "ts": r[1],
                "exchange": r[2],
                "side": r[3],
                "price": r[4],
                "size": r[5],
                "filled": r[6],
                "status": r[7],
            }
            for r in rows
        ]

    def pnl(self) -> float:
        # Very simple PnL: assume YES pays 1 if event occurs; we compute theoretical pnl for fully hedged pairs
        trades = self.all_trades()
        # compute net exposure per exchange-side
        exposure = 0.0
        cashflow = 0.0
        for t in trades:
            # buy means pay price*filled, exposure += filled if buying YES, but sides are symmetric in our sim
            if t["side"] == "buy":
                cashflow -= t["price"] * t["filled"]
                exposure += t["filled"]
            else:
                cashflow += t["price"] * t["filled"]
                exposure -= t["filled"]

        # Without event resolution we return gross cashflow as proxy
        return cashflow

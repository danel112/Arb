
from dataclasses import dataclass
from typing import Optional
import os
from dotenv import load_dotenv


# Load .env if present
load_dotenv()


@dataclass
class ExchangeConfig:
    name: str
    rest_url: Optional[str] = None
    ws_url: Optional[str] = None
    taker_fee: float = 0.0  # absolute fraction, e.g. 0.002
    maker_fee: float = 0.0
    rate_limit_per_min: int = 60


@dataclass
class Config:
    market_symbol: str = os.getenv("MARKET_SYMBOL", "BTC-15m")
    poll_interval: float = float(os.getenv("POLL_INTERVAL", "1.0"))
    min_spread: float = float(os.getenv("MIN_SPREAD", "0.002"))
    max_position_size: float = float(os.getenv("MAX_POSITION_SIZE", "1.0"))
    order_timeout: float = float(os.getenv("ORDER_TIMEOUT", "5.0"))
    simulation: bool = os.getenv("SIMULATION", "True").lower() in ("1", "true", "yes")
    polymarket: ExchangeConfig = ExchangeConfig(
        name="polymarket",
        rest_url=os.getenv("POLY_REST_URL"),
        ws_url=os.getenv("POLY_WS_URL"),
        taker_fee=float(os.getenv("POLY_TAKER_FEE", "0.002")),
    )
    kalshi: ExchangeConfig = ExchangeConfig(
        name="kalshi",
        rest_url=os.getenv("KAL_REST_URL"),
        ws_url=os.getenv("KAL_WS_URL"),
        taker_fee=float(os.getenv("KAL_TAKER_FEE", "0.002")),
    )


cfg = Config()

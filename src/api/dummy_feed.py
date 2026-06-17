"""테스트용 더미 틱 데이터 생성기."""

from __future__ import annotations

import random
import time
from datetime import datetime, timezone
from typing import Iterator

from src.api.connector import Tick

# 종목별 기준 가격 (나스닥 선물 근사값)
_BASE_PRICES: dict[str, float] = {
    "NQ": 18500.0,
    "MNQ": 18500.0,
    "ES": 5300.0,
    "YM": 39500.0,
    "RTY": 2100.0,
}


def stream_dummy_ticks(symbol: str, stop_event) -> Iterator[Tick]:
    """
    API 없이 로직 테스트를 위한 가짜 틱 스트림.
    각 종목마다 독립적인 랜덤 워크 가격을 생성합니다.
    """
    base = _BASE_PRICES.get(symbol, 10000.0)
    price = base
    rng = random.Random(hash(symbol) & 0xFFFFFFFF)

    while not stop_event.is_set():
        delta = rng.uniform(-0.75, 0.75)
        price = max(base * 0.95, min(base * 1.05, price + delta))
        spread = rng.uniform(0.25, 1.0)
        bid = round(price - spread / 2, 2)
        ask = round(price + spread / 2, 2)
        volume = rng.randint(1, 50)

        yield Tick(
            symbol=symbol,
            timestamp=datetime.now(timezone.utc),
            price=round(price, 2),
            volume=volume,
            bid=bid,
            ask=ask,
        )

        # 더미이므로 CPU 과부하 방지용 짧은 대기 (실제 API는 blocking 수신)
        time.sleep(rng.uniform(0.02, 0.08))

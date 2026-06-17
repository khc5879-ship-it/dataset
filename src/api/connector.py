"""실제 브로커/데이터 API 연동 (스텁)."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Iterator

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Tick:
    symbol: str
    timestamp: datetime
    price: float
    volume: int
    bid: float | None = None
    ask: float | None = None

    def to_csv_row(self) -> list[str]:
        return [
            self.timestamp.isoformat(),
            self.symbol,
            f"{self.price:.4f}",
            str(self.volume),
            "" if self.bid is None else f"{self.bid:.4f}",
            "" if self.ask is None else f"{self.ask:.4f}",
        ]


CSV_HEADER = ["timestamp", "symbol", "price", "volume", "bid", "ask"]


def stream_ticks(symbol: str, stop_event) -> Iterator[Tick]:
    """
    실제 API에서 틱 스트림을 수신합니다.

    ------------------------------------------------------------------
    [실제 API 연동 시 이 함수 본문을 구현하세요]

    예시 연동 포인트:
      1. API 인증 (API Key / OAuth / 세션 토큰)
         # api_key = os.environ["NASDAQ_API_KEY"]
         # client = YourBrokerClient(api_key)

      2. 종목 구독
         # client.subscribe(symbol, channel="ticks")

      3. 수신 루프
         # for raw in client.stream():
         #     if stop_event.is_set():
         #         break
         #     tick = Tick(
         #         symbol=symbol,
         #         timestamp=parse_ts(raw["time"]),
         #         price=float(raw["last"]),
         #         volume=int(raw["size"]),
         #         bid=float(raw.get("bid")) if raw.get("bid") else None,
         #         ask=float(raw.get("ask")) if raw.get("ask") else None,
         #     )
         #     yield tick

      4. 연결 종료 / 재연결
         # client.unsubscribe(symbol)
    ------------------------------------------------------------------
    """
    raise NotImplementedError(
        "실제 API 연동이 구현되지 않았습니다. "
        "config.yaml에서 use_dummy_feed: true 로 테스트하거나 "
        "src/api/connector.py의 stream_ticks()를 구현하세요."
    )


def create_tick_stream(symbol: str, stop_event, use_dummy: bool) -> Iterator[Tick]:
    """설정에 따라 더미 또는 실제 API 스트림을 반환."""
    if use_dummy:
        from src.api.dummy_feed import stream_dummy_ticks

        return stream_dummy_ticks(symbol, stop_event)
    return stream_ticks(symbol, stop_event)

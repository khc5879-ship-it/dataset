"""멀티스레드 틱 수집기."""

from __future__ import annotations

import logging
import threading

from src.api.connector import create_tick_stream
from src.config_loader import AppConfig
from src.data_manager import DailyCsvWriter

logger = logging.getLogger(__name__)


class TickCollector:
    """최대 5개 종목을 동시에 수집합니다 (종목당 1 스레드)."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._stop_event = threading.Event()
        self._threads: list[threading.Thread] = []
        self._writer = DailyCsvWriter(config.data_dir, config.retention_days)

    def _worker(self, symbol: str) -> None:
        logger.info("[%s] 수집 시작", symbol)
        try:
            stream = create_tick_stream(
                symbol, self._stop_event, self.config.use_dummy_feed
            )
            for tick in stream:
                if self._stop_event.is_set():
                    break
                self._writer.write_tick(tick)
        except Exception:
            logger.exception("[%s] 수집 중 오류", symbol)
        finally:
            logger.info("[%s] 수집 종료", symbol)

    def start(self) -> None:
        for symbol in self.config.symbols:
            thread = threading.Thread(
                target=self._worker,
                name=f"collector-{symbol}",
                args=(symbol,),
                daemon=True,
            )
            thread.start()
            self._threads.append(thread)
        logger.info("수집 스레드 %d개 시작: %s", len(self._threads), self.config.symbols)

    def stop(self) -> None:
        self._stop_event.set()
        for thread in self._threads:
            thread.join(timeout=5)
        self._writer.close()
        logger.info("수집기 종료")

    def wait(self) -> None:
        for thread in self._threads:
            thread.join()

    def run_periodic_cleanup(self, interval_sec: int, stop_event: threading.Event) -> None:
        """주기적으로 오래된 파일을 정리하는 백그라운드 스레드."""
        def _loop() -> None:
            while not stop_event.is_set():
                stop_event.wait(interval_sec)
                if stop_event.is_set():
                    break
                self._writer.cleanup_old_files()

        t = threading.Thread(target=_loop, name="cleanup", daemon=True)
        t.start()

"""일별 CSV 저장 및 보관 기간 관리."""

from __future__ import annotations

import csv
import logging
import threading
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from src.api.connector import CSV_HEADER, Tick

logger = logging.getLogger(__name__)


class DailyCsvWriter:
    """종목별 1일 1 CSV 파일에 틱을 기록합니다."""

    def __init__(self, data_dir: Path, retention_days: int) -> None:
        self.data_dir = data_dir
        self.retention_days = retention_days
        self._lock = threading.Lock()
        self._handles: dict[tuple[str, date], tuple[csv.writer, object]] = {}
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.cleanup_old_files()

    def _file_path(self, symbol: str, day: date) -> Path:
        symbol_dir = self.data_dir / symbol
        symbol_dir.mkdir(parents=True, exist_ok=True)
        return symbol_dir / f"{day.isoformat()}.csv"

    def _get_writer(self, symbol: str, day: date) -> csv.writer:
        key = (symbol, day)
        if key not in self._handles:
            path = self._file_path(symbol, day)
            is_new = not path.exists()
            fh = path.open("a", newline="", encoding="utf-8")
            writer = csv.writer(fh)
            if is_new:
                writer.writerow(CSV_HEADER)
            self._handles[key] = (writer, fh)
        return self._handles[key][0]

    def write_tick(self, tick: Tick) -> None:
        day = tick.timestamp.astimezone(timezone.utc).date()
        with self._lock:
            writer = self._get_writer(tick.symbol, day)
            writer.writerow(tick.to_csv_row())
            _, fh = self._handles[(tick.symbol, day)]
            fh.flush()

    def close(self) -> None:
        with self._lock:
            for _, fh in self._handles.values():
                fh.close()
            self._handles.clear()

    def cleanup_old_files(self) -> None:
        """retention_days를 초과한 CSV 파일을 삭제."""
        if self.retention_days <= 0:
            return

        cutoff = datetime.now(timezone.utc).date() - timedelta(days=self.retention_days)
        removed = 0

        for csv_path in self.data_dir.rglob("*.csv"):
            try:
                file_date = date.fromisoformat(csv_path.stem)
            except ValueError:
                continue
            if file_date < cutoff:
                csv_path.unlink(missing_ok=True)
                removed += 1

        if removed:
            logger.info("오래된 CSV %d개 삭제 (기준일: %s 이전)", removed, cutoff)

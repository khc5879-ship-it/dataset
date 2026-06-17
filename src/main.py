"""나스닥 선물 틱 수집기 메인 진입점."""

from __future__ import annotations

import argparse
import logging
import signal
import sys
import threading
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path

from src.collector import TickCollector
from src.config_loader import get_project_root, load_config
from src.updater import auto_update_if_needed


def setup_logging(log_dir: Path) -> None:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "collector.log"

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(fmt)
    root.addHandler(console)

    file_handler = RotatingFileHandler(
        log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(fmt)
    root.addHandler(file_handler)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="해외 나스닥 선물 틱 데이터 수집기")
    parser.add_argument(
        "--skip-update",
        action="store_true",
        help="시작 시 GitHub 자동 업데이트 건너뛰기",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="설정 파일 경로 (기본: config.yaml)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = get_project_root()
    setup_logging(root / "logs")

    logger = logging.getLogger(__name__)
    logger.info("프로젝트 루트: %s", root)

    try:
        config = load_config(args.config)
    except (FileNotFoundError, ValueError) as exc:
        logger.error("설정 로드 실패: %s", exc)
        return 1

    if not args.skip_update and config.update.enabled:
        updated = auto_update_if_needed(enabled=True)
        if updated:
            logger.info(
                "코드가 업데이트되었습니다. 변경 사항을 반영하려면 프로그램을 재시작하세요."
            )

    collector = TickCollector(config)
    shutdown = threading.Event()

    def _handle_signal(signum, frame) -> None:
        logger.info("종료 신호 수신 (%s)", signum)
        shutdown.set()
        collector.stop()

    signal.signal(signal.SIGINT, _handle_signal)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_signal)

    collector.start()

    cleanup_interval = max(config.retention_days, 1) * 3600
    collector.run_periodic_cleanup(cleanup_interval, shutdown)

    update_interval = config.update.check_interval_sec
    logger.info(
        "수집 중... (종목: %s, 더미모드: %s)",
        ", ".join(config.symbols),
        config.use_dummy_feed,
    )

    try:
        while not shutdown.is_set():
            if update_interval > 0 and config.update.enabled and not args.skip_update:
                if shutdown.wait(update_interval):
                    break
                if auto_update_if_needed(enabled=True):
                    logger.info("업데이트 적용됨. 재시작 권장.")
            else:
                collector.wait()
                break
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt")
    finally:
        collector.stop()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

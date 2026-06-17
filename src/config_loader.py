"""설정 파일 로더."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

MAX_SYMBOLS = 5


@dataclass
class UpdateConfig:
    enabled: bool = True
    repo_url: str = ""
    check_interval_sec: int = 3600


@dataclass
class AppConfig:
    symbols: list[str] = field(default_factory=list)
    data_dir: Path = Path("data")
    retention_days: int = 7
    update: UpdateConfig = field(default_factory=UpdateConfig)
    use_dummy_feed: bool = True

    @classmethod
    def from_dict(cls, raw: dict[str, Any], base_dir: Path) -> AppConfig:
        symbols = raw.get("symbols", [])[:MAX_SYMBOLS]
        if not symbols:
            raise ValueError("config.yaml에 최소 1개 종목(symbols)이 필요합니다.")

        update_raw = raw.get("update", {})
        update = UpdateConfig(
            enabled=bool(update_raw.get("enabled", True)),
            repo_url=str(update_raw.get("repo_url", "")),
            check_interval_sec=int(update_raw.get("check_interval_sec", 3600)),
        )

        data_dir = base_dir / raw.get("data_dir", "data")

        return cls(
            symbols=symbols,
            data_dir=data_dir,
            retention_days=int(raw.get("retention_days", 7)),
            update=update,
            use_dummy_feed=bool(raw.get("use_dummy_feed", True)),
        )


def get_project_root() -> Path:
    """PyInstaller exe / 일반 실행 모두에서 프로젝트 루트를 반환."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def resolve_config_path(config_path: Path | None = None) -> Path:
    """config.yaml 위치 탐색 (exe 옆 > 번들 내부)."""
    if config_path:
        return config_path

    root = get_project_root()
    beside_exe = root / "config.yaml"
    if beside_exe.exists():
        return beside_exe

    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        bundled = Path(bundle_dir) / "config.yaml"
        if bundled.exists():
            return bundled

    return beside_exe


def load_config(config_path: Path | None = None) -> AppConfig:
    root = get_project_root()
    path = resolve_config_path(config_path)
    local_path = root / "config.local.yaml"

    if not path.exists():
        raise FileNotFoundError(f"설정 파일을 찾을 수 없습니다: {path}")

    with path.open(encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    if local_path.exists():
        with local_path.open(encoding="utf-8") as f:
            local_raw = yaml.safe_load(f) or {}
        raw = _deep_merge(raw, local_raw)

    return AppConfig.from_dict(raw, root)


def _deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged

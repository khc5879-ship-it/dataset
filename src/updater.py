"""GitHub 저장소 자동 업데이트 (git pull)."""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path

from src.config_loader import get_project_root

logger = logging.getLogger(__name__)


def _run_git(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def is_git_repo(path: Path) -> bool:
    result = _run_git(["rev-parse", "--is-inside-work-tree"], cwd=path)
    return result.returncode == 0 and result.stdout.strip() == "true"


def check_for_updates(repo_path: Path | None = None) -> bool:
    """
    원격 저장소와 비교해 로컬이 뒤처졌는지 확인.
    Returns: True if updates are available.
    """
    root = repo_path or get_project_root()
    if not is_git_repo(root):
        logger.warning("Git 저장소가 아닙니다. 자동 업데이트를 건너뜁니다: %s", root)
        return False

    _run_git(["fetch", "--quiet"], cwd=root)
    local = _run_git(["rev-parse", "HEAD"], cwd=root)
    remote = _run_git(["rev-parse", "@{u}"], cwd=root)

    if local.returncode != 0 or remote.returncode != 0:
        logger.warning("Git HEAD/원격 브랜치 확인 실패")
        return False

    return local.stdout.strip() != remote.stdout.strip()


def pull_updates(repo_path: Path | None = None) -> bool:
    """
    git pull로 최신 코드를 받습니다.
    Returns: True if pull succeeded.
    """
    root = repo_path or get_project_root()
    if not is_git_repo(root):
        return False

    logger.info("업데이트 다운로드 중 (git pull)...")
    result = _run_git(["pull", "--ff-only"], cwd=root)

    if result.returncode != 0:
        logger.error("git pull 실패: %s", result.stderr.strip())
        return False

    logger.info("업데이트 완료: %s", result.stdout.strip() or "Already up to date.")
    return True


def auto_update_if_needed(enabled: bool = True) -> bool:
    """
    업데이트가 있으면 pull 수행.
    Returns: True if an update was applied (재시작 필요할 수 있음).
    """
    if not enabled:
        return False

    try:
        if check_for_updates():
            return pull_updates()
    except FileNotFoundError:
        logger.warning("git 명령을 찾을 수 없습니다. PATH에 Git을 설치하세요.")
    except Exception:
        logger.exception("자동 업데이트 중 오류")

    return False

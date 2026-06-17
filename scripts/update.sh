#!/usr/bin/env bash
# GitHub 저장소 자동 업데이트

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "[update] GitHub 자동 업데이트 확인..."

if ! command -v git >/dev/null 2>&1; then
  echo "[update] Git이 없습니다. 업데이트를 건너뜁니다."
  exit 0
fi

if [[ ! -d "$ROOT/.git" ]]; then
  echo "[update] .git 없음. clone 후 사용: git clone YOUR_REPO_URL $ROOT"
  exit 0
fi

git -C "$ROOT" fetch --quiet || { echo "[update] fetch 실패"; exit 0; }

LOCAL="$(git -C "$ROOT" rev-parse HEAD)"
REMOTE="$(git -C "$ROOT" rev-parse '@{u}')"

if [[ "$LOCAL" == "$REMOTE" ]]; then
  echo "[update] 이미 최신 버전입니다."
  exit 0
fi

echo "[update] 새 커밋 발견. git pull..."
git -C "$ROOT" pull --ff-only
echo "[update] 업데이트 완료."

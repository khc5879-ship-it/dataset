#!/usr/bin/env bash
# 나스닥 틱 수집기 실행 (Linux/macOS)

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "[run] 작업 디렉터리: $ROOT"

if [[ -f "$ROOT/scripts/update.sh" ]]; then
  bash "$ROOT/scripts/update.sh"
fi

if [[ -f "$ROOT/dist/nasdaq-tick-collector/nasdaq-tick-collector" ]]; then
  exec "$ROOT/dist/nasdaq-tick-collector/nasdaq-tick-collector" "$@"
fi

if [[ -f "$ROOT/dist/nasdaq-tick-collector" ]]; then
  exec "$ROOT/dist/nasdaq-tick-collector" "$@"
fi

if [[ -f "$ROOT/.venv/bin/python" ]]; then
  exec "$ROOT/.venv/bin/python" "$ROOT/run.py" "$@"
fi

exec python3 "$ROOT/run.py" "$@"

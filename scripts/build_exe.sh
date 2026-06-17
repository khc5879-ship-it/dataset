#!/usr/bin/env bash
# PyInstaller exe/Linux 바이너리 빌드

set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate

pip install -r requirements.txt
pip install pyinstaller

pyinstaller \
  --name nasdaq-tick-collector \
  --onedir \
  --console \
  --clean \
  --add-data "config.yaml:." \
  --hidden-import yaml \
  --paths "$ROOT" \
  "$ROOT/run.py"

cp config.yaml dist/nasdaq-tick-collector/
mkdir -p dist/nasdaq-tick-collector/data dist/nasdaq-tick-collector/logs

echo "[build] 완료: dist/nasdaq-tick-collector/"

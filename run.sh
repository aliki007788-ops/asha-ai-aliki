#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PYVER'
import sys
if sys.version_info < (3, 10):
    raise SystemExit("ASHA Web requires Python 3.10 or newer")
PYVER
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
ENV_ARGS=()
if [[ -f .env ]]; then ENV_ARGS+=(--env-file .env); fi
exec uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 "${ENV_ARGS[@]}"

#!/usr/bin/env bash
set -euo pipefail

python3 src/main.py

PORT="${PORT:-8888}"
if command -v lsof >/dev/null 2>&1 && lsof -nP -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Port $PORT is already in use; using 8000 instead."
    PORT=8000
fi

cd docs && python3 -m http.server "$PORT"
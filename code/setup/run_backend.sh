#!/usr/bin/env bash
# /code/setup/run_backend.sh
# Runs the FastAPI backend server on http://127.0.0.1:8000.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

cd "$BACKEND_DIR"

VENV_PATH="$(pipenv --venv | tr -d '\r')"
if [ -f "$VENV_PATH/Scripts/python.exe" ]; then
    exec "$VENV_PATH/Scripts/python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
else
    exec "$VENV_PATH/bin/python" -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
fi

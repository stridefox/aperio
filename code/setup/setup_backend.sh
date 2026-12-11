#!/usr/bin/env bash
# /code/setup/setup_backend.sh
# Installs the backend's packages, sets up the database if it isn't yet, and starts the
# FastAPI server on http://127.0.0.1:8000.

set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

echo "=========================================="
echo " Setting up Aperio Backend"
echo "=========================================="

cd "$BACKEND_DIR"

ensure_env_file

# 1. Install backend dependencies via Pipenv
if ! command -v pipenv >/dev/null 2>&1; then
    echo "[ERROR] pipenv is not installed. Run 'pip install pipenv' first."
    exit 1
fi
echo "[INFO] Installing backend dependencies with pipenv..."
pipenv install
VENV_PATH="$(pipenv --venv 2>/dev/null | tr -d '\r')"

# 2. Resolve the virtualenv Python executable (supports both Windows Git Bash and Unix)
if [ -f "$VENV_PATH/Scripts/python.exe" ]; then
    VENV_PYTHON="$VENV_PATH/Scripts/python.exe"
elif [ -f "$VENV_PATH/bin/python" ]; then
    VENV_PYTHON="$VENV_PATH/bin/python"
else
    echo "[ERROR] Could not locate Python inside the Pipenv virtual environment ($VENV_PATH)."
    exit 1
fi

# 3. Set up the database (does nothing if it already is)
bash "$SCRIPT_DIR/setup_database.sh"

# 4. Start the FastAPI backend server
echo "[INFO] Starting FastAPI backend server on http://127.0.0.1:8000 ..."
exec "$VENV_PYTHON" -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

#!/usr/bin/env bash
# /code/setup/setup_backend.sh
# Sets up and starts the Aperio FastAPI backend server.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/../backend" && pwd)"

echo "=========================================="
echo " Setting up Aperio Backend"
echo "=========================================="

cd "$BACKEND_DIR"

# 1. Verify .env file exists
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "[INFO] .env not found. Copying from .env.example..."
        cp .env.example .env
        echo "[WARN] Please update code/backend/.env with your actual database and JWT settings."
    else
        echo "[WARN] code/backend/.env not found. Make sure environment variables are configured."
    fi
fi

# 2. Install backend dependencies via Pipenv
if command -v pipenv >/dev/null 2>&1; then
    echo "[INFO] Installing backend dependencies with pipenv..."
    pipenv install
    VENV_PATH="$(pipenv --venv 2>/dev/null | tr -d '\r')"
else
    echo "[ERROR] pipenv is not installed. Run 'pip install pipenv' first."
    exit 1
fi

# 3. Resolve the virtualenv Python executable (supports both Windows Git Bash and Unix)
if [ -f "$VENV_PATH/Scripts/python.exe" ]; then
    VENV_PYTHON="$VENV_PATH/Scripts/python.exe"
elif [ -f "$VENV_PATH/bin/python" ]; then
    VENV_PYTHON="$VENV_PATH/bin/python"
else
    echo "[ERROR] Could not locate Python inside the Pipenv virtual environment ($VENV_PATH)."
    exit 1
fi

# 4. Start the FastAPI backend server
echo "[INFO] Starting FastAPI backend server on http://127.0.0.1:8000 ..."
exec "$VENV_PYTHON" -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

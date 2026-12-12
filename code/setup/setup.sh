#!/usr/bin/env bash
# /code/setup/setup.sh
# 1. Checks (and fixes PATH / installs) required tools: Python, Pipenv, MySQL, Node.js, npm, React.js
# 2. Runs setup_backend.sh, setup_frontend.sh, and setup_database.sh
# 3. Starts the backend and frontend via run.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

echo "Checking required software and tools..."

# 1. Python
if command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
else
    echo "Error: Python is not installed."
    exit 1
fi
echo "[OK] Python: $($PYTHON_CMD --version 2>&1)"

# 2. Pipenv (auto-install via pip if missing)
if ! command -v pipenv >/dev/null 2>&1; then
    echo "[INFO] Pipenv not found. Installing pipenv..."
    "$PYTHON_CMD" -m pip install pipenv
    ensure_paths
fi
echo "[OK] Pipenv: $(pipenv --version 2>&1)"

# 3. MySQL client (auto-detected from Program Files by common.sh)
if ! command -v mysql >/dev/null 2>&1; then
    echo "Error: MySQL client is not installed."
    exit 1
fi
echo "[OK] MySQL: $(mysql --version 2>&1)"

# 4. Node.js & npm
command -v node >/dev/null 2>&1 || { echo "Error: Node.js is not installed."; exit 1; }
command -v npm  >/dev/null 2>&1 || { echo "Error: npm is not installed."; exit 1; }
echo "[OK] Node.js: $(node --version 2>&1), npm: v$(npm --version 2>&1)"

# 5. React.js
grep -q '"react"' "$FRONTEND_DIR/package.json" || { echo "Error: React.js is not configured in frontend/package.json."; exit 1; }
echo "[OK] React.js configured in frontend/package.json"

# Run one-time setup steps
bash "$SCRIPT_DIR/setup_backend.sh"
bash "$SCRIPT_DIR/setup_frontend.sh"
bash "$SCRIPT_DIR/setup_database.sh"

echo "Setup complete! Launching backend and frontend..."
exec bash "$SCRIPT_DIR/run.sh"

#!/usr/bin/env bash
# /code/setup/setup.sh
# Verifies required dependencies (MySQL, Python, Pipenv, Node.js, npm, React.js), sets up
# the database, then starts the backend and frontend. Run it from any folder: bash code/setup/setup.sh

set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

echo "=========================================="
echo " Aperio Environment & Dependency Check"
echo "=========================================="

MISSING_DEPS=0

# 1. Check Python (the Pipfile asks for 3.14; pipenv can also find a python3.14 next to an older default)
PYTHON_CMD=""
for candidate in python3.14 python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_CMD="$candidate"
        break
    fi
done

if [ -n "$PYTHON_CMD" ]; then
    echo "[OK] Python found: $($PYTHON_CMD --version 2>&1)"
    if ! "$PYTHON_CMD" -c 'import sys; sys.exit(sys.version_info < (3, 14))' 2>/dev/null; then
        echo "[WARN] The backend's Pipfile requires Python 3.14. If pipenv can't find it, install Python 3.14."
    fi
else
    echo "[ERROR] Python is not installed or not in PATH."
    MISSING_DEPS=1
fi

# 2. Check Pipenv
if command -v pipenv >/dev/null 2>&1; then
    echo "[OK] Pipenv found: $(pipenv --version 2>&1)"
else
    echo "[ERROR] Pipenv is not installed. Install it with: pip install pipenv"
    MISSING_DEPS=1
fi

# 3. Check MySQL (the mysql client is what loads the database's SQL files)
if command -v mysql >/dev/null 2>&1; then
    echo "[OK] MySQL client found: $(mysql --version 2>&1)"
elif command -v mysqld >/dev/null 2>&1 || sc query MySQL80 >/dev/null 2>&1 || sc query MySQL >/dev/null 2>&1; then
    echo "[ERROR] MySQL Server is installed, but the mysql command-line client isn't in PATH."
    echo "        Add MySQL Server's bin folder (e.g. C:\\Program Files\\MySQL\\MySQL Server 8.0\\bin) to PATH."
    MISSING_DEPS=1
else
    echo "[ERROR] MySQL is not installed or not found in PATH."
    MISSING_DEPS=1
fi

# 4. Check Node.js & npm
if command -v node >/dev/null 2>&1; then
    echo "[OK] Node.js found: $(node --version 2>&1)"
else
    echo "[ERROR] Node.js is not installed or not in PATH."
    MISSING_DEPS=1
fi

if command -v npm >/dev/null 2>&1; then
    echo "[OK] npm found: v$(npm --version 2>&1)"
else
    echo "[ERROR] npm is not installed or not in PATH."
    MISSING_DEPS=1
fi

# 5. Check React.js in frontend
if [ -f "$FRONTEND_DIR/package.json" ] && grep -q '"react"' "$FRONTEND_DIR/package.json"; then
    if [ -d "$FRONTEND_DIR/node_modules/react" ]; then
        echo "[OK] React.js is configured and installed in code/frontend."
    else
        echo "[INFO] React.js is listed in package.json (will be installed by setup_frontend.sh)."
    fi
else
    echo "[ERROR] React.js dependency not found in code/frontend/package.json."
    MISSING_DEPS=1
fi

# 6. Check backend Pipfile
if [ -f "$BACKEND_DIR/Pipfile" ]; then
    echo "[OK] Backend Pipfile found in code/backend."
else
    echo "[ERROR] Pipfile not found in code/backend."
    MISSING_DEPS=1
fi

if [ "$MISSING_DEPS" -ne 0 ]; then
    echo "=========================================="
    echo "[ERROR] Missing required components. Please install the missing tools above and try again."
    echo "=========================================="
    exit 1
fi

echo "=========================================="
echo " All prerequisite checks passed!"
echo "=========================================="

ensure_env_file

# Runs here, in the foreground, so it can ask for the first admin's details.
# setup_backend.sh runs it again, but by then there's nothing left to do.
bash "$SCRIPT_DIR/setup_database.sh"

# Clean up background backend process when this script exits
BACKEND_PID=""
cleanup() {
    if [ -n "$BACKEND_PID" ] && kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo ""
        echo "[INFO] Stopping backend server (PID: $BACKEND_PID)..."
        kill "$BACKEND_PID" 2>/dev/null || true
    fi
}
trap cleanup EXIT INT TERM

# Start backend in background, then start frontend
bash "$SCRIPT_DIR/setup_backend.sh" &
BACKEND_PID=$!

# Wait for the backend to answer before starting the frontend, so their startup logs don't mix
echo "[INFO] Waiting for the backend to start..."
for _ in $(seq 1 120); do
    if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo "[ERROR] The backend stopped during setup. See its output above."
        exit 1
    fi
    if (exec 3<>/dev/tcp/127.0.0.1/8000) 2>/dev/null; then
        break
    fi
    sleep 1
done

bash "$SCRIPT_DIR/setup_frontend.sh"

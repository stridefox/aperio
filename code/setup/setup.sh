#!/usr/bin/env bash
# /code/setup/setup.sh
# Verifies required dependencies (MySQL, Python, Pipenv, Node.js, npm, React.js)
# and launches both the backend and frontend setup scripts.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/../backend" && pwd)"
FRONTEND_DIR="$(cd "$SCRIPT_DIR/../frontend" && pwd)"

echo "=========================================="
echo " Aperio Environment & Dependency Check"
echo "=========================================="

MISSING_DEPS=0

# 1. Check Python
if command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD=""
fi

if [ -n "$PYTHON_CMD" ]; then
    echo "[OK] Python found: $($PYTHON_CMD --version 2>&1)"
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

# 3. Check MySQL
if command -v mysql >/dev/null 2>&1; then
    echo "[OK] MySQL client found: $(mysql --version 2>&1)"
elif command -v mysqld >/dev/null 2>&1; then
    echo "[OK] MySQL server found: $(mysqld --version 2>&1)"
elif sc query MySQL80 >/dev/null 2>&1 || sc query MySQL >/dev/null 2>&1; then
    echo "[OK] MySQL Windows service detected."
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

# Wait briefly so backend startup logs appear cleanly before frontend starts
sleep 2

bash "$SCRIPT_DIR/setup_frontend.sh"

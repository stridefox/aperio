#!/usr/bin/env bash
# /code/setup/run.sh
# Runs both the backend and the frontend (use this after running setup.sh once).

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
    [ -n "$BACKEND_PID" ]  && kill "$BACKEND_PID"  2>/dev/null || true
    [ -n "$FRONTEND_PID" ] && kill "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Starting Aperio Backend (http://127.0.0.1:8000)..."
bash "$SCRIPT_DIR/run_backend.sh" &
BACKEND_PID=$!

echo "Starting Aperio Frontend (http://localhost:5173)..."
bash "$SCRIPT_DIR/run_frontend.sh" &
FRONTEND_PID=$!

wait

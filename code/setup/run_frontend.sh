#!/usr/bin/env bash
# /code/setup/run_frontend.sh
# Runs the React + Vite frontend server on http://localhost:5173.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

cd "$FRONTEND_DIR"

exec npm run dev

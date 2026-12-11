#!/usr/bin/env bash
# /code/setup/setup_frontend.sh
# Sets up and starts the Aperio React + Vite frontend development server.

set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

echo "=========================================="
echo " Setting up Aperio Frontend"
echo "=========================================="

cd "$FRONTEND_DIR"

# 1. Install frontend dependencies when they're missing or package-lock.json has changed since
if [ ! -d "node_modules" ] || [ "package-lock.json" -nt "node_modules/.package-lock.json" ]; then
    echo "[INFO] Installing frontend npm packages..."
    npm install
else
    echo "[INFO] Frontend packages are up to date."
fi

# 2. Start the Vite React development server
echo "[INFO] Starting React frontend server on http://localhost:5173 ..."
exec npm run dev

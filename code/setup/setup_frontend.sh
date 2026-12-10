#!/usr/bin/env bash
# /code/setup/setup_frontend.sh
# Sets up and starts the Aperio React + Vite frontend development server.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$(cd "$SCRIPT_DIR/../frontend" && pwd)"

echo "=========================================="
echo " Setting up Aperio Frontend"
echo "=========================================="

cd "$FRONTEND_DIR"

# 1. Install frontend dependencies if node_modules is missing
if [ ! -d "node_modules" ]; then
    echo "[INFO] Installing frontend npm packages..."
    npm install
else
    echo "[INFO] Frontend node_modules already present."
fi

# 2. Start the Vite React development server
echo "[INFO] Starting React frontend server..."
exec npm run dev

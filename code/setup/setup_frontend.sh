#!/usr/bin/env bash
# /code/setup/setup_frontend.sh
# One-time setup for the frontend: installs npm packages.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/../frontend"

echo "Installing frontend dependencies..."
npm install

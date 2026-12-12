#!/usr/bin/env bash
# /code/setup/setup_backend.sh
# One-time setup for the backend: ensures .env exists and installs Pipenv packages.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/../backend"

cd "$BACKEND_DIR"

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    cp .env.example .env
    echo "Created code/backend/.env from .env.example."
fi

echo "Installing backend dependencies..."
pipenv install

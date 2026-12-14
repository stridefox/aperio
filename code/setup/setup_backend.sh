#!/usr/bin/env bash
# /code/setup/setup_backend.sh
# One-time setup for the backend: ensures .env exists and installs Pipenv packages.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/../backend"

cd "$BACKEND_DIR"

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    secret="$(LC_ALL=C tr -dc 'a-f0-9' < /dev/urandom | head -c 64)"
    awk -v secret="$secret" '/^JWT_SECRET_KEY=/ { print "JWT_SECRET_KEY=" secret; next } { print }' .env.example > .env
    echo "Created code/backend/.env from .env.example, with a random JWT_SECRET_KEY."
fi

echo "Installing backend dependencies..."
pipenv install

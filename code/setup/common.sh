#!/usr/bin/env bash
# /code/setup/common.sh
# Helpers shared by the setup scripts. Source it; don't run it.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/../backend" && pwd)"
FRONTEND_DIR="$(cd "$SCRIPT_DIR/../frontend" && pwd)"
ENV_FILE="$BACKEND_DIR/.env"

# Prints KEY's value from code/backend/.env without running the file as shell code.
read_env() {
    local line
    line="$(grep -E "^[[:space:]]*$1[[:space:]]*=" "$ENV_FILE" 2>/dev/null | tail -n 1 | tr -d '\r')" || true
    line="${line#*=}"
    line="${line#"${line%%[![:space:]]*}"}"
    line="${line%"${line##*[![:space:]]}"}"
    if [[ "$line" =~ ^\"(.*)\"$ || "$line" =~ ^\'(.*)\'$ ]]; then
        line="${BASH_REMATCH[1]}"
    fi
    printf '%s' "$line"
}

# Sets KEY=value in code/backend/.env, replacing the line if KEY is already there.
set_env() {
    local tmp
    tmp="$(mktemp)"
    awk -v key="$1" -v value="$2" '
        $0 ~ "^[[:space:]]*" key "[[:space:]]*=" { if (!done) print key "=" value; done = 1; next }
        { print }
        END { if (!done) print key "=" value }
    ' "$ENV_FILE" > "$tmp" && mv "$tmp" "$ENV_FILE"
}

# Creates code/backend/.env from .env.example with a random JWT secret.
# Returns 1 when it had to create the file, because DB_PASSWORD still needs filling in.
ensure_env_file() {
    if [ -f "$ENV_FILE" ]; then
        return 0
    fi

    if [ ! -f "$BACKEND_DIR/.env.example" ]; then
        echo "[ERROR] code/backend/.env and code/backend/.env.example are both missing."
        return 1
    fi

    local secret
    if command -v openssl >/dev/null 2>&1; then
        secret="$(openssl rand -hex 32)"
    else
        secret="$(LC_ALL=C tr -dc 'a-f0-9' < /dev/urandom | head -c 64)"
    fi

    awk -v secret="$secret" '/^JWT_SECRET_KEY=/ { print "JWT_SECRET_KEY=" secret; next } { print }' \
        "$BACKEND_DIR/.env.example" > "$ENV_FILE"

    echo "[ACTION] Created code/backend/.env from .env.example, with a random JWT_SECRET_KEY."
    echo "         Set DB_PASSWORD (and any other DB_* value that differs for your MySQL server),"
    echo "         then run this script again."
    return 1
}

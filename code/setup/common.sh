#!/usr/bin/env bash
# /code/setup/common.sh
# Shared helpers for setup and run scripts.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(cd "$SCRIPT_DIR/../backend" && pwd)"
FRONTEND_DIR="$(cd "$SCRIPT_DIR/../frontend" && pwd)"
ENV_FILE="$BACKEND_DIR/.env"

# Automatically add common Windows install locations for MySQL, Python, Pipenv, and Node.js to PATH
ensure_paths() {
    local dir
    for dir in \
        "/c/Program Files/MySQL"/MySQL\ Server*/bin \
        "/c/Program Files (x86)/MySQL"/MySQL\ Server*/bin \
        "/c/Program Files/nodejs" \
        "$HOME/AppData/Local/Python"/pythoncore-*/Scripts \
        "$HOME/AppData/Local/Python"/pythoncore-* \
        "$HOME/AppData/Roaming/Python"/Python*/Scripts; do
        if [ -d "$dir" ] && [[ ":$PATH:" != *":$dir:"* ]]; then
            export PATH="$dir:$PATH"
        fi
    done
}

ensure_paths

# Reads KEY from code/backend/.env (handles spaces around '=' safely)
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

# Updates KEY = value in code/backend/.env
set_env() {
    local tmp
    tmp="$(mktemp)"
    awk -v key="$1" -v value="$2" '
        $0 ~ "^[[:space:]]*" key "[[:space:]]*=" { if (!done) print key " = " value; done = 1; next }
        { print }
        END { if (!done) print key " = " value }
    ' "$ENV_FILE" > "$tmp" && mv "$tmp" "$ENV_FILE"
}

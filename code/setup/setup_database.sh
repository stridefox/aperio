#!/usr/bin/env bash
# /code/setup/setup_database.sh
# Creates the database and loads:
#   1. DDLs (ddl.sql)
#   2. Basic data (basicdata.sql) and Mock data (mockdata.sql)
#   3. Functions
#   4. Procedures
#   5. Triggers and Events
# and writes each permission's ID into code/backend/.env as PERM_<NAME>.
#
# Usage: bash setup_database.sh [--reset]
#   --reset   Drops the database and builds it again (asks you to confirm first).

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

RESET=0
for arg in "$@"; do
    case "$arg" in
        --reset) RESET=1 ;;
        *) echo "[ERROR] Unknown option: $arg (use --reset)"; exit 1 ;;
    esac
done

SQL_DIR="$BACKEND_DIR/database/researchinfo/sql"

DB_HOST="$(read_env DB_HOST)"
DB_PORT="$(read_env DB_PORT)"
DB_USER="$(read_env DB_USER)"
DB_PASSWORD="$(read_env DB_PASSWORD)"
DB_NAME="$(read_env DB_NAME)"

# Default DB_HOST to localhost if set to 'mysql' on a local machine
if [ "$DB_HOST" = "mysql" ] || [ -z "$DB_HOST" ]; then
    DB_HOST="localhost"
    set_env DB_HOST "localhost"
fi
DB_PORT="${DB_PORT:-3306}"
DB_USER="${DB_USER:-root}"
DB_NAME="${DB_NAME:-aperio_research_catalog}"

# Test MySQL connection; if password in .env fails, prompt once and save to .env
while ! MYSQL_PWD="$DB_PASSWORD" mysql -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER" -e "SELECT 1" >/dev/null 2>&1; do
    if [ -t 0 ]; then
        echo "[INFO] Could not connect to MySQL at $DB_HOST:$DB_PORT as '$DB_USER' with the password in .env."
        read -r -s -p "Enter MySQL password for '$DB_USER'@'$DB_HOST': " DB_PASSWORD
        echo ""
        set_env DB_PASSWORD "$DB_PASSWORD"
    else
        echo "[ERROR] Could not connect to MySQL at $DB_HOST:$DB_PORT as '$DB_USER'. Update DB_PASSWORD in code/backend/.env."
        exit 1
    fi
done

export MYSQL_PWD="$DB_PASSWORD"
MYSQL_CMD=(mysql -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER")

# The backend reads each endpoint's permission ID from .env, so copy them from the Permissions table
sync_permission_ids() {
    local name id
    while IFS=$'\t' read -r name id; do
        set_env "PERM_$(printf '%s' "$name" | tr '[:lower:]' '[:upper:]')" "$id"
    done < <("${MYSQL_CMD[@]}" -N -e "SELECT permission_name, permission_id FROM $DB_NAME.Permissions ORDER BY permission_id" | tr -d '\r')
    echo "[OK] Wrote the permission IDs to code/backend/.env."
}

if [ "$RESET" -eq 1 ]; then
    if [ -t 0 ]; then
        echo "[WARN] --reset deletes the database '$DB_NAME' and everything in it."
        read -r -p "       Type the database name to confirm: " confirm
        if [ "$confirm" != "$DB_NAME" ]; then
            echo "[INFO] Names didn't match. Nothing was changed."
            exit 1
        fi
    fi
    "${MYSQL_CMD[@]}" -e "DROP DATABASE IF EXISTS \`$DB_NAME\`"
    echo "[OK] Dropped database '$DB_NAME'."
fi

# Skip if the database is already populated
EXISTING_USERS="$("${MYSQL_CMD[@]}" -N -e "SELECT COUNT(*) FROM $DB_NAME.Users" 2>/dev/null || echo 0)"
if [ "${EXISTING_USERS:-0}" -gt 0 ]; then
    sync_permission_ids
    echo "[OK] Database '$DB_NAME' is already set up. To rebuild it from scratch, run: bash setup_database.sh --reset"
    exit 0
fi

echo "1. Creating database and loading DDLs..."
"${MYSQL_CMD[@]}" < "$SQL_DIR/ddl.sql"

echo "2. Loading basic data and mock data..."
# Default admin password is 'admin123' hashed with Argon2id
ADMIN_HASH='$argon2id$v=19$m=65536,t=3,p=4$qPKw4kDO6AwgOaVi9/LmBw$2+pz0oe5l9Fza7j2znG3IRZ7g+vXH9b6g1docucSCsg'
VENV_PATH="$(cd "$BACKEND_DIR" && pipenv --venv 2>/dev/null | tr -d '\r')" || true
VENV_PY="$VENV_PATH/bin/python"
[ -f "$VENV_PATH/Scripts/python.exe" ] && VENV_PY="$VENV_PATH/Scripts/python.exe"
if [ -n "$VENV_PATH" ] && [ -f "$VENV_PY" ]; then
    ADMIN_HASH="$("$VENV_PY" -c "from pwdlib import PasswordHash; print(PasswordHash.recommended().hash('${ADMIN_PASSWORD:-admin123}'))" 2>/dev/null | tr -d '\r' || echo "$ADMIN_HASH")"
fi

{
    echo "SET FOREIGN_KEY_CHECKS = 0;"
    echo "SET @aperio_admin_username = '${ADMIN_USERNAME:-admin}';"
    echo "SET @aperio_admin_email = '${ADMIN_EMAIL:-admin@aperio.local}';"
    echo "SET @aperio_admin_first_name = '${ADMIN_FIRST_NAME:-Admin}';"
    echo "SET @aperio_admin_last_name = '${ADMIN_LAST_NAME:-User}';"
    echo "SET @aperio_admin_password_hash = '$ADMIN_HASH';"
    cat "$SQL_DIR/basicdata.sql"
    echo "SET FOREIGN_KEY_CHECKS = 1;"
} | "${MYSQL_CMD[@]}" "$DB_NAME"

"${MYSQL_CMD[@]}" "$DB_NAME" < "$SQL_DIR/mockdata.sql"

echo "3. Loading SQL functions..."
for file in "$SQL_DIR/functions"/*.sql "$BACKEND_DIR"/features/*/sql/functions.sql "$BACKEND_DIR"/features/*/*/sql/functions.sql; do
    [ -f "$file" ] && "${MYSQL_CMD[@]}" "$DB_NAME" < "$file"
done

echo "4. Loading SQL procedures..."
for file in "$SQL_DIR/procedures"/*.sql "$BACKEND_DIR"/features/*/sql/procedures.sql "$BACKEND_DIR"/features/*/*/sql/procedures.sql; do
    [ -f "$file" ] && "${MYSQL_CMD[@]}" "$DB_NAME" < "$file"
done

echo "5. Loading SQL triggers and events..."
for file in "$SQL_DIR/triggers"/*.sql "$BACKEND_DIR"/features/*/sql/triggers.sql "$BACKEND_DIR"/features/*/*/sql/triggers.sql; do
    [ -f "$file" ] && "${MYSQL_CMD[@]}" "$DB_NAME" < "$file"
done
for file in "$BACKEND_DIR"/features/*/sql/event.sql; do
    [ -f "$file" ] && "${MYSQL_CMD[@]}" "$DB_NAME" < "$file" >/dev/null 2>&1 || true
done

sync_permission_ids

echo "[OK] Database '$DB_NAME' setup completed (default login: '${ADMIN_USERNAME:-admin}' / '${ADMIN_PASSWORD:-admin123}')."

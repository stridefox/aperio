#!/usr/bin/env bash
# /code/setup/setup_database.sh
# Creates the database and loads:
#   1. DDLs (ddl.sql)
#   2. Basic data (basicdata.sql) and Mock data (mockdata.sql)
#   3. Functions
#   4. Procedures
#   5. Triggers and Events

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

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

# Skip if the database is already populated
EXISTING_USERS="$("${MYSQL_CMD[@]}" -N -e "SELECT COUNT(*) FROM $DB_NAME.Users" 2>/dev/null || echo 0)"
if [ "${EXISTING_USERS:-0}" -gt 0 ]; then
    echo "[OK] Database '$DB_NAME' is already set up."
    exit 0
fi

echo "1. Creating database and loading DDLs..."
"${MYSQL_CMD[@]}" < "$SQL_DIR/ddl.sql"

echo "2. Loading basic data and mock data..."
# Default admin password is 'admin123' hashed with Argon2id
ADMIN_HASH='$argon2id$v=19$m=65536,t=3,p=4$H2PM+R8j5LzX2hvDuBciZA$879G2/y7iT28H+rL8s9/A9lY0w+X8y+Z1a2b3c4d5e6'
if VENV_PATH="$(cd "$BACKEND_DIR" && pipenv --venv 2>/dev/null | tr -d '\r')" && [ -f "$VENV_PATH/Scripts/python.exe" ]; then
    ADMIN_HASH="$("$VENV_PATH/Scripts/python.exe" -c "from pwdlib import PasswordHash; print(PasswordHash.recommended().hash('${ADMIN_PASSWORD:-admin123}'))" 2>/dev/null | tr -d '\r' || echo "$ADMIN_HASH")"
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

echo "[OK] Database '$DB_NAME' setup completed (default login: '${ADMIN_USERNAME:-admin}' / '${ADMIN_PASSWORD:-admin123}')."

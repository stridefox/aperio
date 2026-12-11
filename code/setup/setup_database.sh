#!/usr/bin/env bash
# /code/setup/setup_database.sh
# Creates the Aperio MySQL database: tables, SQL routines, scheduled events, seed data
# and the first admin user. Does nothing if the database is already set up.
#
# Usage: bash setup_database.sh [--reset]
#   --reset   Drops the database and builds it again (asks you to confirm first).
#
# The first admin's details are read from ADMIN_USERNAME, ADMIN_EMAIL, ADMIN_FIRST_NAME,
# ADMIN_LAST_NAME and ADMIN_PASSWORD when they are set, and asked for otherwise.

set -Eeuo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

SQL_DIR="$BACKEND_DIR/database/researchinfo/sql"
# The SQL files name this database directly, so DB_NAME has to match it.
EXPECTED_DB_NAME="aperio_research_catalog"

RESET=0
for arg in "$@"; do
    case "$arg" in
        --reset) RESET=1 ;;
        -h|--help) sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "[ERROR] Unknown option: $arg (use --reset or --help)"; exit 1 ;;
    esac
done

echo "=========================================="
echo " Setting up the Aperio database"
echo "=========================================="

if ! command -v mysql >/dev/null 2>&1; then
    echo "[ERROR] The mysql command-line client isn't in PATH. It's needed to create the database."
    echo "        On Windows, add MySQL Server's bin folder (e.g. C:\\Program Files\\MySQL\\MySQL Server 8.0\\bin) to PATH."
    exit 1
fi

ensure_env_file

DB_HOST="$(read_env DB_HOST)"
DB_PORT="$(read_env DB_PORT)"
DB_USER="$(read_env DB_USER)"
DB_NAME="$(read_env DB_NAME)"
export MYSQL_PWD="$(read_env DB_PASSWORD)"

for key in DB_HOST DB_PORT DB_USER DB_NAME; do
    if [ -z "${!key}" ]; then
        echo "[ERROR] $key is empty in code/backend/.env."
        exit 1
    fi
done

if [ "$DB_NAME" != "$EXPECTED_DB_NAME" ]; then
    echo "[ERROR] DB_NAME in code/backend/.env is '$DB_NAME', but the SQL files create '$EXPECTED_DB_NAME'."
    echo "        Set DB_NAME=$EXPECTED_DB_NAME."
    exit 1
fi

run_mysql() {
    mysql --host="$DB_HOST" --port="$DB_PORT" --user="$DB_USER" "$@"
}

# The backend reads each endpoint's permission ID from .env (PERM_<PERMISSION_NAME>), so copy them from the database.
sync_permission_ids() {
    local name id
    while IFS=$'\t' read -r name id; do
        set_env "PERM_$(printf '%s' "$name" | tr '[:lower:]' '[:upper:]')" "$id"
    done < <(run_mysql -N -e "SELECT permission_name, permission_id FROM $DB_NAME.Permissions ORDER BY permission_id")
    echo "[OK] Wrote the permission IDs to code/backend/.env."
}

if ! run_mysql -e "SELECT 1" >/dev/null 2>&1; then
    echo "[ERROR] Couldn't connect to MySQL at $DB_HOST:$DB_PORT as '$DB_USER'."
    echo "        Check that the MySQL server is running and that the DB_* values in code/backend/.env are right."
    exit 1
fi
echo "[OK] Connected to MySQL at $DB_HOST:$DB_PORT as '$DB_USER'."

table_count="$(run_mysql -N -e "SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = '$DB_NAME'")"

if [ "$table_count" -gt 0 ] && [ "$RESET" -eq 0 ]; then
    user_count="$(run_mysql -N -e "SELECT COUNT(*) FROM $DB_NAME.Users" 2>/dev/null || echo 0)"
    if [ "$user_count" -gt 0 ]; then
        sync_permission_ids
        echo "[OK] Database '$DB_NAME' is already set up. To rebuild it from scratch, run: bash setup_database.sh --reset"
        exit 0
    fi
    echo "[ERROR] Database '$DB_NAME' exists but has no users, so an earlier setup didn't finish."
    echo "        Run: bash setup_database.sh --reset"
    exit 1
fi

if [ "$RESET" -eq 1 ] && [ "$table_count" -gt 0 ]; then
    if [ ! -t 0 ]; then
        echo "[ERROR] --reset deletes all data, so it has to be confirmed in a terminal."
        exit 1
    fi
    echo "[WARN] --reset deletes the database '$DB_NAME' and everything in it."
    read -r -p "       Type the database name to confirm: " confirm
    if [ "$confirm" != "$DB_NAME" ]; then
        echo "[INFO] Names didn't match. Nothing was changed."
        exit 1
    fi
fi

# --- The first admin user -------------------------------------------------------

ask() {
    local var="$1" label="$2" default="${3:-}" answer
    if [ -n "${!var:-}" ]; then
        return
    fi
    if [ ! -t 0 ]; then
        echo "[ERROR] $var isn't set and there's no terminal to ask for it."
        exit 1
    fi
    if [ -n "$default" ]; then
        read -r -p "  $label [$default]: " answer
        answer="${answer:-$default}"
    else
        read -r -p "  $label: " answer
    fi
    printf -v "$var" '%s' "$answer"
}

ask_password() {
    local second
    if [ -n "${ADMIN_PASSWORD:-}" ]; then
        return
    fi
    if [ ! -t 0 ]; then
        echo "[ERROR] ADMIN_PASSWORD isn't set and there's no terminal to ask for it."
        exit 1
    fi
    while true; do
        read -r -s -p "  Password (at least 8 characters): " ADMIN_PASSWORD; echo
        read -r -s -p "  Password again: " second; echo
        if [ "$ADMIN_PASSWORD" != "$second" ]; then
            echo "  The passwords don't match. Try again."
        elif [ "${#ADMIN_PASSWORD}" -lt 8 ]; then
            echo "  Use at least 8 characters."
        else
            break
        fi
    done
}

echo "[INFO] Details for the first admin user (you'll log in with these):"
ask ADMIN_USERNAME "Username" "admin"
ask ADMIN_EMAIL "Email"
ask ADMIN_FIRST_NAME "First name"
ask ADMIN_LAST_NAME "Last name"
ask_password

if [[ ! "$ADMIN_USERNAME" =~ ^[A-Za-z][A-Za-z0-9._-]{2,29}$ ]]; then
    echo "[ERROR] The username must be 3-30 letters, digits, '.', '_' or '-', starting with a letter."
    exit 1
fi
if [[ ${#ADMIN_EMAIL} -gt 50 || ! "$ADMIN_EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$ ]]; then
    echo "[ERROR] '$ADMIN_EMAIL' isn't a valid email address (50 characters at most)."
    exit 1
fi
for var in ADMIN_FIRST_NAME ADMIN_LAST_NAME; do
    value="${!var}"
    if [ -z "$value" ] || [ "${#value}" -gt 30 ]; then
        echo "[ERROR] First and last name are required (30 characters at most)."
        exit 1
    fi
done
if [ "${#ADMIN_PASSWORD}" -lt 8 ]; then
    echo "[ERROR] ADMIN_PASSWORD must be at least 8 characters."
    exit 1
fi

# The password is hashed with the backend's own hasher, so the backend's packages are needed.
cd "$BACKEND_DIR"
if ! pipenv run python -c "import pwdlib" >/dev/null 2>&1; then
    echo "[INFO] Installing backend dependencies with pipenv (needed to hash the password)..."
    pipenv install
fi
ADMIN_PASSWORD_HASH="$(printf '%s' "$ADMIN_PASSWORD" | pipenv run python -c \
    "import sys; from pwdlib import PasswordHash; print(PasswordHash.recommended().hash(sys.stdin.read()))" \
    2>/dev/null | tail -n 1)"
if [[ ! "$ADMIN_PASSWORD_HASH" =~ ^\$argon2 ]]; then
    echo "[ERROR] Couldn't hash the admin password with the backend's pipenv environment."
    exit 1
fi

sql_string() {
    local quote="'" backslash='\' value="$1"
    value="${value//"$backslash"/$backslash$backslash}"
    printf "'%s'" "${value//"$quote"/$quote$quote}"
}

# --- Loading the SQL files --------------------------------------------------------

load_failed() {
    echo "[ERROR] Setup stopped partway. Fix the error above, then run: bash setup_database.sh --reset"
}
trap load_failed ERR

load() {
    echo "[INFO] Loading ${1#"$BACKEND_DIR/"}"
    run_mysql < "$1" >/dev/null
}

if [ "$RESET" -eq 1 ]; then
    echo "[INFO] Dropping database '$DB_NAME'..."
    run_mysql -e "DROP DATABASE IF EXISTS $DB_NAME"
fi

load "$SQL_DIR/ddl.sql"

# Shared routines first, then each feature's. MySQL resolves calls between routines when
# they run, so only functions -> procedures -> triggers needs to be in order.
FEATURE_SQL_DIRS=()
while IFS= read -r dir; do
    FEATURE_SQL_DIRS+=("$dir")
done < <(find "$BACKEND_DIR/features" -type d -name sql | sort)

for kind in functions procedures triggers; do
    for file in "$SQL_DIR/$kind"/*.sql; do
        if [ -f "$file" ]; then load "$file"; fi
    done
    for dir in "${FEATURE_SQL_DIRS[@]}"; do
        if [ -f "$dir/$kind.sql" ]; then load "$dir/$kind.sql"; fi
    done
done

# Events need the event scheduler, which needs extra privileges to turn on, so a failure only warns.
for dir in "${FEATURE_SQL_DIRS[@]}"; do
    for file in "$dir"/event*.sql; do
        [ -f "$file" ] || continue
        echo "[INFO] Loading ${file#"$BACKEND_DIR/"}"
        if ! run_mysql < "$file" >/dev/null; then
            echo "[WARN] Couldn't load this event. The app still works; turn on MySQL's event_scheduler and load it again."
        fi
    done
done

echo "[INFO] Loading database/researchinfo/sql/basicdata.sql"
{
    printf 'SET @aperio_admin_username = %s;\n' "$(sql_string "$ADMIN_USERNAME")"
    printf 'SET @aperio_admin_email = %s;\n' "$(sql_string "$ADMIN_EMAIL")"
    printf 'SET @aperio_admin_first_name = %s;\n' "$(sql_string "$ADMIN_FIRST_NAME")"
    printf 'SET @aperio_admin_last_name = %s;\n' "$(sql_string "$ADMIN_LAST_NAME")"
    printf 'SET @aperio_admin_password_hash = %s;\n' "$(sql_string "$ADMIN_PASSWORD_HASH")"
    cat "$SQL_DIR/basicdata.sql"
} | run_mysql >/dev/null

load "$SQL_DIR/mockdata.sql"
sync_permission_ids

trap - ERR
echo "=========================================="
echo " Database '$DB_NAME' is ready. Log in as '$ADMIN_USERNAME'."
echo "=========================================="

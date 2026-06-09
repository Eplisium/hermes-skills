#!/usr/bin/env bash
# backup-wow-db.sh - Automated WoW database backup
# Usage: ./backup-wow-db.sh [--keep-days N] [--backup-dir DIR]

set -e

BACKUP_DIR="${BACKUP_DIR:-$HOME/backups/wow}"
MYSQL_USER="${MYSQL_USER:-root}"
MYSQL_PASS="${MYSQL_PASS:-}"
KEEP_DAYS="${KEEP_DAYS:-7}"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --keep-days)
            KEEP_DAYS="$2"
            shift 2
            ;;
        --backup-dir)
            BACKUP_DIR="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

TIMESTAMP=$(date +%Y%m%d-%H%M%S)
TARGET_DIR="${BACKUP_DIR}/wow-${TIMESTAMP}"

echo "Creating backup: $TARGET_DIR"

# Create backup directory
mkdir -p "$TARGET_DIR"

# Build mysql args
MYSQL_ARGS="-u${MYSQL_USER}"
[[ -n "$MYSQL_PASS" ]] && MYSQL_ARGS="$MYSQL_ARGS -p${MYSQL_PASS}"

# Backup databases (try both AC and TC naming conventions)
for DB in acore_auth acore_characters acore_world auth characters world; do
    if mysql $MYSQL_ARGS -e "USE $DB" 2>/dev/null; then
        echo "Backing up $DB..."
        mysqldump $MYSQL_ARGS --single-transaction --quick "$DB" > "${TARGET_DIR}/${DB}.sql"
    fi
done

# Backup map/vmap data if it exists
DATA_DIR="${DATA_DIR:-/opt/azerothcore/data}"
if [[ -d "$DATA_DIR" ]]; then
    echo "Backing up maps/vmaps..."
    tar -czf "${TARGET_DIR}/data.tar.gz" -C "$DATA_DIR" maps vmaps mmaps 2>/dev/null || true
fi

# Compress final backup
echo "Compressing backup..."
tar -czf "${BACKUP_DIR}/wow-${TIMESTAMP}.tar.gz" -C "$BACKUP_DIR" "wow-${TIMESTAMP}"

# Clean up uncompressed directory
rm -rf "$TARGET_DIR"

# Remove old backups
echo "Removing backups older than $KEEP_DAYS days..."
find "$BACKUP_DIR" -name "wow-*.tar.gz" -mtime +$KEEP_DAYS -delete

echo "Backup complete: ${BACKUP_DIR}/wow-${TIMESTAMP}.tar.gz"
#!/usr/bin/env sh
set -eu

BACKUP_FILE="${1:-cyberlab_sentinel_backup.sql}"
pg_dump "$DATABASE_URL" > "$BACKUP_FILE"
echo "Backup written to $BACKUP_FILE"

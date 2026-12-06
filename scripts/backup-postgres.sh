#!/usr/bin/env bash
set -euo pipefail
: "${DATABASE_URL:?Set DATABASE_URL to a PostgreSQL connection string}"
: "${BACKUP_DIR:?Set BACKUP_DIR to a protected backup directory}"
mkdir -p "$BACKUP_DIR"
chmod 700 "$BACKUP_DIR"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="$BACKUP_DIR/arya-university-${STAMP}.dump"
PG_DUMP_URL="$(printf '%s' "$DATABASE_URL" | sed 's#^postgresql+psycopg://#postgresql://#')"
pg_dump --format=custom --no-owner --no-acl "$PG_DUMP_URL" --file "$OUT"
chmod 600 "$OUT"
sha256sum "$OUT" > "$OUT.sha256"
echo "Backup created: $OUT"
echo "Copy this encrypted artifact off-host and perform a restore drill before relying on it."

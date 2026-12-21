#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
DATA_DIR="$SCRIPT_DIR/data"
STAGING_DIR=$(mktemp -d "$SCRIPT_DIR/.data-staging.XXXXXX")
BACKUP_DIR=""

cleanup() {
    rm -rf "$STAGING_DIR"
    if [[ -n "$BACKUP_DIR" && -d "$BACKUP_DIR" ]]; then
        rm -rf "$DATA_DIR"
        mv "$BACKUP_DIR" "$DATA_DIR"
    fi
}
trap cleanup EXIT

URL=${WEBPACK_URL:-https://static-assets-prod.epicgames.com/epic-store/static/webpack/}
URL="${URL%/}/"

curl --fail --show-error --location --silent \
    --connect-timeout 30 --max-time 120 \
    --output "$STAGING_DIR/loadable-stats.json" \
    "${URL}loadable-stats.json"

DATA_FOLDER="$STAGING_DIR" "${PYTHON:-python}" "$SCRIPT_DIR/download.py"

if [[ -d "$DATA_DIR" ]]; then
    BACKUP_DIR=$(mktemp -d "$SCRIPT_DIR/.data-backup.XXXXXX")
    rmdir "$BACKUP_DIR"
    mv "$DATA_DIR" "$BACKUP_DIR"
fi

mv "$STAGING_DIR" "$DATA_DIR"
if [[ -n "$BACKUP_DIR" ]]; then
    rm -rf "$BACKUP_DIR"
fi
trap - EXIT

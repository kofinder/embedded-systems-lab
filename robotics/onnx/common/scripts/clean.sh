#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
rm -rf -- "$PROJECT_DIR/build"
rm -f -- "$MODEL_PATH"
if [[ -d "$PROJECT_DIR/src" ]]; then
    find "$PROJECT_DIR/src" -type d -name '__pycache__' -prune -exec rm -rf -- {} +
fi
printf 'Cleaned generated artifacts for %s.\n' "$PROJECT_NAME"

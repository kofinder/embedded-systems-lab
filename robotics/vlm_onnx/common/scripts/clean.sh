#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
rm -rf -- "$PROJECT_DIR/build" "$PROJECT_DIR/src/__pycache__"
rm -f -- "$MODEL_PATH" "$PROJECT_DIR/model/test.txt" "$PROJECT_DIR/model/reference.npz" "$PROJECT_DIR/model/export.json"

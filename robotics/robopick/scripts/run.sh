#!/usr/bin/env bash
set -euo pipefail
: "${PROJECT_ROOT:?Run make run}"
cd "$PROJECT_ROOT"
exec "$BUILD_DIR/robopick" --model "$MODEL" "$@"

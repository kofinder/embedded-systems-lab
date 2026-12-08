#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
run_cpp() {
    if [[ ! -x "$APP_PATH" ]]; then
        printf 'Executable not found: %s\nRun make build first.\n' "$APP_PATH" >&2
        exit 1
    fi
    "$APP_PATH" "$MODEL_PATH"
}
case "${1:-all}" in
    python) require_file "$MODEL_PATH" "Run make generate first."; run_python inference.py ;;
    cpp) require_file "$MODEL_PATH" "Run make generate first."; run_cpp ;;
    all) require_file "$MODEL_PATH" "Run make generate first."; run_python inference.py; run_cpp ;;
    *) echo 'Usage: make run MODE=python|cpp|all' >&2; exit 2 ;;
esac

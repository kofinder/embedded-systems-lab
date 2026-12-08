#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_ready
require_file "$MODEL_PATH" 'Run make generate first.'
run_cpp() { [[ -x "$APP_PATH" ]] || { echo 'Run make build first.' >&2; exit 1; }; "$APP_PATH" "$MODEL_PATH"; }
case "${1:-all}" in
 python) run_python inference.py ;;
 cpp) run_cpp ;;
 all) run_python inference.py; run_cpp ;;
 *) echo 'Usage: make run MODE=python|cpp|all' >&2; exit 2 ;;
esac

#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_file "$MODEL_PATH" 'Run make generate first.'
case "${1:-all}" in
 python) run_python inference.py;;
 cpp) require_file "$APP_PATH" 'Run make build first.'; "$APP_PATH" "$MODEL_PATH";;
 all) run_python inference.py; require_file "$APP_PATH" 'Run make build first.'; "$APP_PATH" "$MODEL_PATH";;
 *) echo 'MODE must be all, python or cpp' >&2; exit 2;;
esac

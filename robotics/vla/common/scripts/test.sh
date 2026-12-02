#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_ready
require_file "$MODEL_PATH" 'Run make generate first.'
ctest --test-dir "$PROJECT_DIR/build" --output-on-failure
if [[ "$PROJECT_NAME" == tiny_vla ]]; then
    run_python test_model.py
else
    require_python
    "$PYTHON" "$COMMON_DIR/verify.py" "$PROJECT_DIR" "$APP_PATH" "$MODEL_PATH"
    if [[ -f "$PROJECT_DIR/src/test_model.py" ]]; then run_python test_model.py; fi
fi

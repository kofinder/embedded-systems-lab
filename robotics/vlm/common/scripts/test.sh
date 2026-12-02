#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
ctest --test-dir "$PROJECT_DIR/build" --output-on-failure
if [[ "$PROJECT_NAME" == tiny_vlm ]]; then
    run_python test_model.py
elif [[ "$PROJECT_NAME" != vlm_inference ]]; then
    require_python
    "$PYTHON" "$COMMON_DIR/verify.py" "$PROJECT_DIR" "$APP_PATH" "$MODEL_PATH"
else
    echo 'Launcher smoke test only; pretrained inference is a manual test.'
fi

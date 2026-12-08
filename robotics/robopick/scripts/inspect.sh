#!/usr/bin/env bash
set -euo pipefail
: "${PROJECT_ROOT:?Run make inspect}"
"$BUILD_DIR/robopick" --model "$MODEL" --inspect
PYTHONPATH="$PROJECT_ROOT/python" "$PYTHON" -m robopick.mujoco.inspect_model --model "$MODEL"

#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
run_python create_model.py
require_file "$MODEL_PATH" "Model generator must save model/$PROJECT_NAME.onnx."

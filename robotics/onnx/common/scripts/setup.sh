#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
require_python
"$PYTHON" -m pip install -r "$COMMON_DIR/requirements.txt"
# Optional lab-specific dependencies.
if [[ -f "$PROJECT_DIR/requirements.txt" ]]; then
    "$PYTHON" -m pip install -r "$PROJECT_DIR/requirements.txt"
fi
"$PYTHON" -c 'import numpy, onnx, onnxruntime; print("numpy:", numpy.__version__, "onnx:", onnx.__version__, "onnxruntime:", onnxruntime.__version__)'

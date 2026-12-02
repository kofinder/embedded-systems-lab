#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
if [[ -z "${VLM_ONNX_PYTHON:-}" && ! -x "$PYTHON" ]]; then
    mkdir -p "$(dirname "$VENV_DIR")"
    python3 -m venv "$VENV_DIR"
fi
require_python
"$PYTHON" -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch>=2.5'
"$PYTHON" -m pip install -r "$COMMON_DIR/requirements.txt"
"$PYTHON" -m pip check
"$PYTHON" -c 'import torch, onnx, onnxruntime; print(torch.__version__, onnx.__version__, onnxruntime.__version__)'

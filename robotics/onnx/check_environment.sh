#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
source env.sh
echo "ROBOT_WS=$ROBOT_WS"
echo "ONNXRUNTIME_ROOT=$ONNXRUNTIME_ROOT"
echo "ONNX_PYTHON=$ONNX_PYTHON"
uname -m
g++ --version | head -1
cmake --version | head -1
test -f "$ONNXRUNTIME_ROOT/include/onnxruntime_cxx_api.h"
test -e "$ONNXRUNTIME_ROOT/lib/libonnxruntime.so"
if [[ -f "$ONNXRUNTIME_ROOT/VERSION_NUMBER" ]]; then echo "Native version: $(cat "$ONNXRUNTIME_ROOT/VERSION_NUMBER")"; fi
"$ONNX_PYTHON" - <<'ENV_PY'
import onnx,onnxruntime,numpy
print("ONNX",onnx.__version__,"ORT",onnxruntime.__version__,"NumPy",numpy.__version__)
print("Providers:",onnxruntime.get_available_providers())
assert "CPUExecutionProvider" in onnxruntime.get_available_providers()
ENV_PY
echo 'Base prerequisites found. Run Project 01 for actual inference/link test.'

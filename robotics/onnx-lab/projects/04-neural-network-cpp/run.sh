#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Source this file; it deliberately does not modify ~/.bashrc or LD_LIBRARY_PATH.
export ROBOT_WS="${ROBOT_WS:-$HOME/workspaces/embedded-systems-lab/robotics}"
export ONNXRUNTIME_ROOT="${ONNXRUNTIME_ROOT:-$ROBOT_WS/third_party/onnxruntime}"
export ONNX_PYTHON="${ONNX_PYTHON:-$ROBOT_WS/.venvs/onnx/bin/python}"
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build --parallel "$(nproc)"
./build/xor_train
"$ONNX_PYTHON" python/create_model.py

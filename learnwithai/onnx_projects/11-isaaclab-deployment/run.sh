#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Source this file; it deliberately does not modify ~/.bashrc or LD_LIBRARY_PATH.
export ROBOT_WS="${ROBOT_WS:-$HOME/workspaces/embedded-systems-lab/robotics}"
export ONNXRUNTIME_ROOT="${ONNXRUNTIME_ROOT:-$ROBOT_WS/third_party/onnxruntime}"
export ONNX_PYTHON="${ONNX_PYTHON:-$ROBOT_WS/.venvs/onnx/bin/python}"
"$ONNX_PYTHON" python/create_model.py
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DONNXRUNTIME_ROOT="$ONNXRUNTIME_ROOT"
cmake --build build --parallel "$(nproc)"
if (( $# == 0 )); then set -- models/demo_policy.onnx models/demo_obs.txt models/demo_expected.txt; fi
"$ONNX_PYTHON" python/check_policy.py "$@"
./build/policy_check "$@"

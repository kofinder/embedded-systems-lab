#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Source this file; it deliberately does not modify ~/.bashrc or LD_LIBRARY_PATH.
export ROBOT_WS="${ROBOT_WS:-$HOME/workspaces/embedded-systems-lab/robotics}"
export ONNXRUNTIME_ROOT="${ONNXRUNTIME_ROOT:-$ROBOT_WS/third_party/onnxruntime}"
export ONNX_PYTHON="${ONNX_PYTHON:-$ROBOT_WS/.venvs/onnx/bin/python}"
TRAIN_PYTHON="${TRAIN_PYTHON:-$ROBOT_WS/.venvs/onnx-train/bin/python}"
if [[ ! -x "$TRAIN_PYTHON" ]]; then echo 'Create the separate training environment using README.md' >&2; exit 1; fi
"$TRAIN_PYTHON" python/train_export.py

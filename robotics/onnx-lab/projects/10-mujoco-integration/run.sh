#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Source this file; it deliberately does not modify ~/.bashrc or LD_LIBRARY_PATH.
export ROBOT_WS="${ROBOT_WS:-$HOME/workspaces/embedded-systems-lab/robotics}"
export ONNXRUNTIME_ROOT="${ONNXRUNTIME_ROOT:-$ROBOT_WS/third_party/onnxruntime}"
export ONNX_PYTHON="${ONNX_PYTHON:-$ROBOT_WS/.venvs/onnx/bin/python}"
"$ONNX_PYTHON" python/create_model.py
if [[ -z "${MUJOCO_ROOT:-}" || -z "${MUJOCO_LIBRARY:-}" ]]; then
  MJ_PYTHON="${MJ_PYTHON:-$ROBOT_WS/.venvs/mujoco/bin/python}"
  MUJOCO_ROOT="$("$MJ_PYTHON" -c 'import mujoco,pathlib; print(pathlib.Path(mujoco.__file__).resolve().parent)')"
  MUJOCO_LIBRARY="$(find "$MUJOCO_ROOT" -maxdepth 1 -name 'libmujoco.so*' | sort | head -1)"
fi
export MUJOCO_ROOT MUJOCO_LIBRARY
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DONNXRUNTIME_ROOT="$ONNXRUNTIME_ROOT" -DMUJOCO_ROOT="$MUJOCO_ROOT" -DMUJOCO_LIBRARY="$MUJOCO_LIBRARY"
cmake --build build --parallel "$(nproc)"
./build/mujoco_policy models/pd.onnx assets/slider.xml

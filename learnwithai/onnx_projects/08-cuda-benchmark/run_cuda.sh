#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Source this file; it deliberately does not modify ~/.bashrc or LD_LIBRARY_PATH.
export ROBOT_WS="${ROBOT_WS:-$HOME/workspaces/embedded-systems-lab/robotics}"
export ONNXRUNTIME_ROOT="${ONNXRUNTIME_ROOT:-$ROBOT_WS/third_party/onnxruntime}"
export ONNX_PYTHON="${ONNX_PYTHON:-$ROBOT_WS/.venvs/onnx/bin/python}"
mode="${1:-cuda-plugin}"
if [[ "$mode" == cuda-legacy ]]; then
  : "${ONNXRUNTIME_GPU_ROOT:?Set path to native GPU ONNX Runtime archive}"
  export ONNXRUNTIME_ROOT="$ONNXRUNTIME_GPU_ROOT"
  shift
elif [[ "$mode" == cuda-plugin ]]; then
  if [[ $# != 2 || ! -f "$2" ]]; then echo 'Usage: ./run_cuda.sh cuda-plugin /absolute/path/to/plugin.so' >&2; exit 1; fi
  plugin="$(realpath "$2")"
else echo 'Unknown CUDA mode' >&2; exit 1; fi
"$ONNX_PYTHON" python/create_model.py
cmake -S . -B build-cuda -DCMAKE_BUILD_TYPE=Release -DONNXRUNTIME_ROOT="$ONNXRUNTIME_ROOT"
cmake --build build-cuda --parallel "$(nproc)"
export LD_LIBRARY_PATH="$ONNXRUNTIME_ROOT/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
if [[ "$mode" == cuda-plugin ]]; then ./build-cuda/benchmark models/benchmark.onnx "$mode" "$plugin"; else ./build-cuda/benchmark models/benchmark.onnx "$mode"; fi

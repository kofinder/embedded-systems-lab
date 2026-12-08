#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
# Source this file; it deliberately does not modify ~/.bashrc or LD_LIBRARY_PATH.
export ROBOT_WS="${ROBOT_WS:-$HOME/workspaces/embedded-systems-lab/robotics}"
export ONNXRUNTIME_ROOT="${ONNXRUNTIME_ROOT:-$ROBOT_WS/third_party/onnxruntime}"
export ONNX_PYTHON="${ONNX_PYTHON:-$ROBOT_WS/.venvs/onnx/bin/python}"
"$ONNX_PYTHON" python/create_model.py
if [[ ! -f /opt/ros/jazzy/setup.bash ]]; then echo 'Install ROS 2 Jazzy; see README.md' >&2; exit 1; fi
# ROS environment hooks are not guaranteed to be nounset-safe.
set +u
source /opt/ros/jazzy/setup.bash
set -u
root="$PWD"
cd ros_ws
colcon build --packages-select onnx_inference_node --cmake-args -DONNXRUNTIME_ROOT="$ONNXRUNTIME_ROOT" -DCMAKE_BUILD_TYPE=Debug
set +u
source install/setup.bash
set -u
ros2 run onnx_inference_node inference --ros-args -p "model_path:=$root/models/linear.onnx"

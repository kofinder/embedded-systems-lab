<!-- Phase 18 | Folder: 18_ros2_integration | Model: ros2_integration.onnx -->

# Phase 18 — ROS 2 Integration

## WHAT / WHY / WHEN / WHERE / HOW
ROS 2 connects independent processes through typed messages. Use it when sensors, perception, visualization and robot application logic must communicate without sharing a process. This lab uses a synthetic camera, two inference subscribers and separate result topics. The model computes RGB means; it is not a trained detector or controller. No actuator commands are produced.

## Architecture
```
/camera/image_raw (sensor_msgs/msg/Image, best effort, volatile)
    |-- onnx_python --> /perception/python/rgb_mean
    |-- onnx_cpp    --> /perception/cpp/rgb_mean
```
Results use std_msgs/msg/Float32MultiArray with reliable default QoS, depth 10. This simple educational message has no timestamp or frame_id; do not assume sequential messages from different subscribers correspond to the same input. A production interface should include the source header, sequence identifier, diagnostics and task-specific types. ROS SensorDataQoS uses best effort, volatile, keep last 5. A reliable subscriber cannot match a best-effort publisher; inspect endpoint QoS when troubleshooting. Slow callbacks may lose frames. Neither ROS 2 nor ORT here provides hard real-time guarantees.

## Model and data contract
Input image FLOAT32 [1,3,32,32], RGB planar, pixels divided by 255. Output rgb_mean FLOAT32 [1,3], R,G,B averages in [0,1]. ReduceMean axes=[2,3], keepdims=0, opset 13, IR 8. No initializers. The camera publishes 32x32 BGR8 frames at nominal 5 Hz, with R=255, B=0 and G increasing by 16 modulo 256. The first frame is [1,0,0] after inference; next [1,16/255,0]. Offline test uses G=128, expected [1,0.5019608,0]. Both languages accept rgb8 and bgr8 and row padding; other resolutions/encodings are rejected. `step` is bytes per row, not pixel count. This avoids requiring cv_bridge in the first lab. For arbitrary camera formats, use cv_bridge and resize deliberately; preserve camera metadata and account for calibration changes.

## Install and run offline
Extract under robotics/onnx. Back up existing files. Existing common/ remains unchanged.
```
cd ~/workspaces/embedded-systems-lab/robotics/onnx/18_ros2_integration
make setup
make generate
make inspect
make build
make run
make test
../../.venvs/onnx/bin/python src/test_pipeline.py
g++ -std=c++17 -DREFERENCE_ONLY src/main.cpp -o /tmp/rosref
/tmp/rosref
```

## ROS 2 setup
Target: Ubuntu 24.04 / ROS 2 Jazzy and Python 3.12. Humble requires its matching system Python (typically 3.10 on Ubuntu 22.04); do not reuse a Python 3.12 venv with Humble binary rclpy. Install ROS using https://docs.ros.org/en/jazzy/Installation.html. With Jazzy installed:
```
sudo apt install python3-colcon-common-extensions python3-venv ros-jazzy-rclcpp ros-jazzy-rclpy ros-jazzy-sensor-msgs ros-jazzy-std-msgs ros-jazzy-launch-ros
source /opt/ros/jazzy/setup.bash
# separate environment using the ROS system interpreter
/usr/bin/python3 -m venv --system-site-packages ../../.venvs/onnx-ros
source ../../.venvs/onnx-ros/bin/activate
python -m pip install numpy onnxruntime
python -c 'import rclpy, numpy, onnxruntime; print(onnxruntime.get_available_providers())'
make ros-build
source ros_ws/install/setup.bash
ros2 launch onnx_perception perception.launch.py model_path:="$PWD/model/ros2_integration.onnx"
```
The Python scripts use /usr/bin/env python3 so keep the ROS-compatible venv active when launching. Model generation can stay in the existing ONNX environment. Native SDK is expected at robotics/third_party/onnxruntime; override with `make ros-build ONNXRUNTIME_ROOT=/absolute/sdk/path`. Use a clean ros_ws/build, install, log when switching SDKs. `make clean` handles the standalone lab, not the nested ROS workspace. ROS package intentionally uses ament_cmake separately from the common standalone CMake build. No cv_bridge dependency for the fixed RGB/BGR lab. To explore cv_bridge on Jazzy install ros-jazzy-cv-bridge and verify its NumPy ABI compatibility in the ROS environment before using it.

## VERIFY topics (second terminal)
Source ROS and the workspace again, activate the ROS venv if needed. Use the same ROS_DOMAIN_ID in each terminal.
```
ros2 node list
ros2 topic list -t
ros2 topic info /camera/image_raw --verbose
ros2 topic hz /camera/image_raw
ros2 topic echo /perception/python/rgb_mean --once
ros2 topic echo /perception/cpp/rgb_mean --once
```
Expect 3 nodes, image topic near 5 Hz, and result vectors [1, G/255, 0]. Separate echo commands may capture different G values; this is not a parity failure. Offline tests provide deterministic parity checks. To visualize image, use RViz2 Image display with best-effort QoS, or rqt_image_view (install ROS GUI packages separately). Stop launch with Ctrl-C. For separate processes use `ros2 run onnx_perception camera.py`, `ros2 run onnx_perception inference_node.py --ros-args -p model_path:="$PWD/model/ros2_integration.onnx"` and the same command with `inference_cpp` replacing `inference_node.py`.

## Experiments
1. Run offline unit tests and calculate mean RGB manually.
2. Inspect ReduceMean axes and output rank.
3. Run camera alone and inspect topic type.
4. Start Python subscriber; echo output.
5. Start C++ subscriber; compare the range and order.
6. Launch all three nodes in one command.
7. Change camera timer to 0.1 s and measure topic frequency.
8. Change camera color bytes; predict outputs.
9. Change encoding to rgb8 without changing bytes; observe swapped channels.
10. Send malformed image data; confirm rejection.
11. Change subscription reliability to reliable; observe incompatibility with best effort.
12. Use debug logging (--ros-args --log-level debug with ros2 run) to observe inference and validation timings.
13. Set an invalid model path; confirm startup fails.
14. Add a stamped custom result interface in a separate package for exact frame association.
15. Plan replacing the toy model with Phase 13 detector: use cv_bridge, letterbox, correct tensor shape, NMS and a typed detection message.

## Knowledge questions
1. What is a node? 2. What is a topic? 3. Why separate processes? 4. What is a message type? 5. What does QoS reliability mean? 6. What is image step? 7. Why reuse a session? 8. Why use separate result topics? 9. Why is a timestamp necessary for frame matching? 10. Why is inference latency not end-to-end latency?

## Verification and limitations
Five Python unit tests and the standalone C++ reference executed successfully in the packaging environment; Python syntax checked. ROS 2, ONNX and native SDK unavailable there, so model generation, full compilation, launch and runtime parity must be verified locally. No real camera, detector, custom messages or actuator integration is included. The project deliberately uses an untrained deterministic image model and separate ROS build to isolate middleware concepts.

## References
- https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Quality-of-Service-Settings.html
- https://docs.ros.org/en/jazzy/How-To-Guides/Using-Python-Packages.html
- https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Launch/Launch-Main.html
- https://onnxruntime.ai/docs/

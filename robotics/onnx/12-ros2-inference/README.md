# Project 12 — ROS 2 robotic AI inference node

## Setup
ROS 2 Jazzy installed at `/opt/ros/jazzy`, with `rclcpp`, `std_msgs`, ament and colcon. See https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html if missing. With ROS apt repo configured, install missing tools with `sudo apt install ros-jazzy-ros-base python3-colcon-common-extensions`.

## Terminal 1 (from project directory)
```bash
./run.sh
```
Generates model, builds isolated `ros_ws` and starts the C++ subscriber/publisher. Leave running. No need to copy into your existing ROS workspace.

## Terminal 2
```bash
source /opt/ros/jazzy/setup.bash
ros2 topic echo /onnx_demo/prediction
```
## Terminal 3
```bash
source /opt/ros/jazzy/setup.bash
ros2 topic pub --once /onnx_demo/input std_msgs/msg/Float32 '{data: 5.0}'
```
Expected output `data: 13.0` and log input=5 prediction=13. Use the same ROS_DOMAIN_ID in all terminals. Ctrl+C to stop each. For a graph, use `rqt_graph` if installed. This is a single-threaded educational inference node, not a hard-real-time controller; it publishes a demo prediction topic only, never `/cmd_vel` or joint commands. See https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Cpp-Publisher-And-Subscriber.html.

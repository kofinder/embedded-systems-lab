# Project 27 — Publish VLA actions over ROS 2

**Goal:** Demonstrate transport of a validated robot action over std_msgs/String; dry-run is available without sourcing ROS 2.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 27
```

Or run from this project directory:

```bash
./run.sh
```

Optional real ROS 2 mode needs Jazzy rclpy, std_msgs and a sourced ROS environment.

## Expected behavior

Default prints a safe ROS 2 payload. --ros publishes it.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Build the included optional C++ rclcpp subscriber and inspect /vla/action in a second terminal.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

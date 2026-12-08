# Optional: ROS 2 Jazzy + C++ subscriber

**Terminal A — build and listen:**

```bash
source /opt/ros/jazzy/setup.bash
cd projects/27_ros2_topic_bridge/ros2_ws
colcon build --packages-select vla_action_listener
source install/setup.bash
ros2 run vla_action_listener listener
```

**Terminal B — publish a validated action:**

```bash
source /opt/ros/jazzy/setup.bash
cd /path/to/learning-30-vla-projects
./run.sh 27 --ros
```

The C++ listener only **logs** JSON text. It does not execute or validate motor commands.
In real systems, use typed ROS 2 messages, explicit joint units and a separate safety controller.

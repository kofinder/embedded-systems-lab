# Project 28: ROS 2 status messages from Isaac Sim

**Track:** ISAAC SIM 6.2 / supported RTX machine required  
**Goal:** Publish a ROS 2 std_msgs/String heartbeat while stepping the simulator.

## Run

From the extracted course root:

```bash
./run.sh 28
```

**Backend:** Isaac Sim python.sh. Run this through a compatible Isaac Sim 6.2 installation or on a remote RTX workstation. On the user’s RTX 3050 6 GB laptop, the official minimum requirements are NOT met. The scene is scripted but this lesson has not been executed in the authoring container.

## Files

- `main.py`: Complete source for this lesson.
- `README.md`: This run guide.
- `../../coursekit/`: Shared, readable helpers for setup, USD/physics and output management.
- `../../outputs/28_ros2_status/`: Files generated when the lesson is run (scene, logs, etc.).

## How to study

Read the `main.py` file, run it, inspect generated outputs, change ONE variable and rerun. For Isaac Sim projects, inspect `outputs/28_ros2_status/scene.usda` in the Isaac Sim editor.

**Exercise:** In a sourced ROS 2 Jazzy terminal, run ros2 topic echo /isaac_course/status during execution. This is a direct Python ROS node, not the OmniGraph ROS 2 bridge.

## Expected result

Publish a ROS 2 std_msgs/String heartbeat while stepping the simulator. The script prints output paths. Exact GPU rendering and dynamics results require an Isaac Sim runtime. No real robot motors are commanded.

## Troubleshooting

- If an Isaac Sim lesson fails at `from isaacsim import SimulationApp`, invoke it with Isaac Sim's `python.sh`, not system Python.
- If renderer initialization fails or reports insufficient VRAM, use a supported cloud/workstation GPU; do not force this onto the RTX 3050 6 GB.
- Keep `ROS_DISTRO=jazzy` and the ROS 2 runtime consistent when trying Project 28.

Docs: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/

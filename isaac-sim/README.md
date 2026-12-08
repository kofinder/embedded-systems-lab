# Isaac Sim 6.2 — 30 Robotics Projects

**An executable teaching package for C++ / ROS 2 / MuJoCo / VLA developers who want to learn NVIDIA Isaac Sim.**

This course is designed to live under the user's established repository:
`~/workspaces/embedded-systems-lab/robotics/learning-30-isaac-sim-projects`.
It does NOT modify the user's pre-existing ROS 2, Isaac Lab, MuJoCo or C++ installations.

## Very important GPU limitation

The user's NVIDIA RTX 3050 Laptop **has only 6 GB VRAM**. NVIDIA lists **GeForce RTX 4080 and 16 GB VRAM** as the Isaac Sim 6.2 baseline. Therefore projects **11–30 require a supported GPU/cloud workstation** and should not be expected to run on this laptop. Projects **01–10 run locally right now** with system Python and (for project 10) G++.

No claim is made that installing an unsupported renderer locally will fix the VRAM limitation. Do not install the large Isaac Sim distribution on the laptop solely to complete this course. Develop offline locally, then copy the course to a remote GPU host.

## Project list

| # | Project | Backend |
|---|---------|---------|
| 01 | USD primitives and meters | Local Python / C++ |
| 02 | Scene layout and object inventory | Local Python / C++ |
| 03 | Robot coordinate frames | Local Python / C++ |
| 04 | Camera pinhole projection | Local Python / C++ |
| 05 | Smooth robot joint trajectory | Local Python / C++ |
| 06 | Differential-drive odometry | Local Python / C++ |
| 07 | Domain randomization manifests | Local Python / C++ |
| 08 | Joint command safety supervisor | Local Python / C++ |
| 09 | VLA observation/action dataset | Local Python / C++ |
| 10 | Python-to-C++ robot command boundary | Local Python / C++ |
| 11 | Isaac Sim startup and USD stage | Isaac Sim 6.2 |
| 12 | USD geometry gallery | Isaac Sim 6.2 |
| 13 | Nested USD Xforms | Isaac Sim 6.2 |
| 14 | USD Preview Surface materials | Isaac Sim 6.2 |
| 15 | Physical light types | Isaac Sim 6.2 |
| 16 | Rigid body and gravity | Isaac Sim 6.2 |
| 17 | Mass and inertial response | Isaac Sim 6.2 |
| 18 | Static collision obstacles | Isaac Sim 6.2 |
| 19 | Revolute physics joint | Isaac Sim 6.2 |
| 20 | Prismatic physics joint | Isaac Sim 6.2 |
| 21 | Fixed joint assembly | Isaac Sim 6.2 |
| 22 | RGB camera USD prims | Isaac Sim 6.2 |
| 23 | Sensor extrinsics and mounting | Isaac Sim 6.2 |
| 24 | Semantic annotations as metadata | Isaac Sim 6.2 |
| 25 | USD external references | Isaac Sim 6.2 |
| 26 | Franka robot from NVIDIA assets | Isaac Sim 6.2 |
| 27 | Humanoid USD layout prototype | Isaac Sim 6.2 |
| 28 | ROS 2 status messages from Isaac Sim | Isaac Sim 6.2 |
| 29 | Replicator synthetic RGB dataset | Isaac Sim 6.2 |
| 30 | End-to-end simulated language-to-action task | Isaac Sim 6.2 |

## Extract into existing robotics workspace

```bash
cd ~/workspaces/embedded-systems-lab/robotics
unzip ~/Downloads/robotics_30_isaac_sim_projects.zip
cd learning-30-isaac-sim-projects
```

## Run the local projects today

No pip install required; projects 01–09 use only the standard library. Project 10 compiles C++17 with your existing `g++`.

```bash
./list.sh
./run.sh 01  # Generate a USDA scene
./run.sh 04  # Camera projection
./run.sh 05  # Joint trajectory
./run.sh 06  # Differential-drive odometry
./run.sh 09  # VLA demonstration dataset
./run.sh 10  # Python -> C++ controller with safety validation
./verify.sh  # Syntax + all 10 offline lessons + output checks
```

Outputs are placed in `outputs/<project_name>/`. Open `.usda` assets in Isaac Sim when you have access to a supported RTX workstation.

## Run projects 11–30 on a compatible GPU workstation

1. Install **Isaac Sim 6.2.0** using NVIDIA's official workstation instructions on supported hardware.
2. Put this entire extracted course folder on that machine.
3. Set the path to the **installed** Isaac Sim `python.sh` launcher. **Do not use system Python or the Isaac Lab uv environment** for these standalone application scripts.

```bash
export ISAACSIM_PYTHON="$HOME/isaacsim/python.sh"  # Adjust to actual installation
export ISAACSIM_HEADLESS=1                         # 0 for a local graphical window
./run.sh 11
./run.sh 16
./run.sh 19
./run.sh 26
./run.sh 29
./run.sh 30
```

On the remote host, use `export ISAACSIM_HEADLESS=1`. Nvidia drivers, render-device compatibility and asset downloads must already work before running those lessons.

### ROS 2 Jazzy

`28_ros2_status` launches a **regular `rclpy` node inside Isaac Sim's Python** and publishes `std_msgs/String` on `/isaac_course/status`; it does **not** use the separate OmniGraph ROS 2 Bridge. On Ubuntu 24.04 the official `python.sh` can configure ROS 2 Jazzy. In another ROS 2 sourced terminal run:

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic echo /isaac_course/status
```

### NVIDIA assets

`26_franka_robot` references a NVIDIA asset using `get_assets_root_path()`. It requires the asset service or a correctly configured local asset root. If your environment cannot access the assets, the lesson will stop with a useful error.

### Replicator

`29_replicator_rgb` uses the official 6.2 Replicator BasicWriter pattern. It writes small RGB/bounding-box data into `outputs/29_replicator_rgb/rgb_frames/`.

### VLA

`30_vla_task_pipeline` is a **rule-based language-to-motion prototype**, NOT an installed or trained GR00T, OpenVLA, or other pretrained VLA model. It demonstrates the data/control boundary and safe rejection of unsupported instructions. Full-scale VLA inference needs a separate model runtime and considerably more GPU memory.

## Directory structure

```text
learning-30-isaac-sim-projects/
  README.md
  GPU_AND_CLOUD_SETUP.md
  course.json
  coursekit/
    offline.py
    sim_core.py
  projects/
    01_usd_primitives/
      main.py
      README.md
    ...
    30_vla_task_pipeline/
      main.py
      README.md
  run.sh
  list.sh
  verify.sh
  outputs/        # Generated at runtime and gitignored
```

## Test coverage and limitations

`verify.sh` checks Python syntax and actually runs projects **01–10** on a normal Linux machine. All generated USDA text is lightweight and is not validated by the Pixar USD runtime locally. Projects **11–30** are syntax-checked only in the authoring environment, because NVIDIA Isaac Sim is not installed there. APIs were designed for 6.2.0, but **full runtime compatibility needs confirmation on a supported GPU machine**. In particular, USD physics joint and robot asset behavior should be inspected interactively; do not assume physically correct articulation or real-world actuator parameters from these learning examples.

## Documentation

- Requirements: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/requirements.html
- Standalone Python: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/python_scripting/manual_standalone_python.html
- Official robot tutorial: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/introduction/quickstart_isaacsim_robot.html
- Replicator: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/replicator_tutorials/tutorial_replicator_getting_started.html

**Safety:** examples command simulated objects, not real motors. Before using controller commands on a physical robot, add joint/velocity/torque limits, e-stop, watchdog, system state monitoring and hardware interlocks.

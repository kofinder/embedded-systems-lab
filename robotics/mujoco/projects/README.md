# 25 C++ Robotics Projects — MuJoCo + MJCF Learning Pack

A hands-on learning track tailored for **Ubuntu 24.04, C++17, MuJoCo 4.0.1, ROS 2 Jazzy**, and an RTX 3050 laptop. The examples run on the CPU and do **not** require NVIDIA Isaac Sim, Isaac Lab, or a paid API.

**25 separate projects**, each with complete `main.cpp`, a working-style MJCF `model.xml`, `CMakeLists.txt`, a detailed `README.md`, and its own `run.sh`. Common helper code lives in `include/lesson.hpp`. All examples are designed as **headless** simulations; optional viewer commands only display the model, not the controller running in another process.

## Install / extraction

Extract this archive **inside your existing robotics workspace**:

```bash
cd ~/workspaces/embedded-systems-lab/robotics
unzip ~/Downloads/robotics_25_cpp_mujoco_projects.zip
cd learning-25-projects
```

If the ZIP file was saved in another location, replace its path above.

### Prerequisites

- Ubuntu 24.04 (x86_64), GCC/G++ 13+, CMake 3.20+, Ninja
- MuJoCo 4.0.1 installed at `~/workspaces/embedded-systems-lab/robotics/.venvs/mujoco`
- Python 3.12 and functioning `import mujoco`

```bash
sudo apt update
sudo apt install -y build-essential cmake ninja-build python3-venv

# Verify existing installation (do not reinstall ROS 2):
~/workspaces/embedded-systems-lab/robotics/.venvs/mujoco/bin/python -c \
  'import mujoco; print(mujoco.__version__)'
```

If your Python environment is in a different location, select it for the runner:

```bash
export MUJOCO_PYTHON=/absolute/path/to/venv/bin/python
```

### Run your first project

```bash
cd ~/workspaces/embedded-systems-lab/robotics/learning-25-projects
./run.sh 01
```

The script performs a CMake Debug build in `.build/01` and runs the lesson. You can also run each project's own `./run.sh` from its directory.

To try the final project:

```bash
./run.sh 25 wave
./run.sh 25 arms_up
./run.sh 25 squat
./run.sh 25 neutral
```

Each run overwrites `projects/25_language_action_dataset/output/language_action.csv`; copy the file between runs to keep different demonstrations.

### Debug with GDB

```bash
# First build the project:
./run.sh 04
# Run under GDB:
gdb --args .build/04/lesson "$(pwd)/projects/04_pd_controller/model.xml"
# Inside GDB: break main; run; next; print ...
```

### View an MJCF robot (independent viewer)

```bash
cd projects/24_humanoid_pose
~/workspaces/embedded-systems-lab/robotics/.venvs/mujoco/bin/python \
  -m mujoco.viewer --mjcf=model.xml
```

The Python viewer does not show the C++ controllers' time evolution; to visualize C++ motion live, a later extension should integrate `mjv_*`/`mjr_*` with GLFW, or stream state to a viewer.

## Learning path

| # | Project | Focus |
|---:|---|---|
| 01 | [Free fall and gravity](projects/01_free_fall/README.md) | Rigid-body motion |
| 02 | [Pendulum fundamentals](projects/02_pendulum/README.md) | Hinge joints and oscillation |
| 03 | [Motor torque commands](projects/03_motor_torque/README.md) | Actuators and control inputs |
| 04 | [PD position control](projects/04_pd_controller/README.md) | Feedback control |
| 05 | [PID with anti-windup](projects/05_pid_antiwindup/README.md) | Integral control |
| 06 | [Joint limits and safety](projects/06_joint_limits/README.md) | Mechanical range limits |
| 07 | [Damping comparison](projects/07_damping_study/README.md) | Joint friction and energy loss |
| 08 | [Read joint sensors](projects/08_joint_sensors/README.md) | Sensor array addressing |
| 09 | [Log simulations to CSV](projects/09_csv_logger/README.md) | Data analysis |
| 10 | [Two-link forward kinematics](projects/10_forward_kinematics/README.md) | Robot kinematics |
| 11 | [Analytic inverse kinematics](projects/11_inverse_kinematics/README.md) | Solve joint angles from target |
| 12 | [End-effector Jacobian](projects/12_jacobian/README.md) | Velocity kinematics |
| 13 | [Gravity-compensated control](projects/13_gravity_compensation/README.md) | Model-based control |
| 14 | [Two-joint trajectory tracking](projects/14_trajectory_tracking/README.md) | Time-based control |
| 15 | [Detect ground contact](projects/15_contact_detection/README.md) | Collision and contact manifolds |
| 16 | [Analyze contact forces](projects/16_contact_forces/README.md) | Normal forces and ground support |
| 17 | [Apply an external push](projects/17_external_forces/README.md) | Disturbance rejection |
| 18 | [Linear actuator positioning](projects/18_linear_cart/README.md) | Prismatic joint control |
| 19 | [Cartpole feedback experiment](projects/19_cartpole_feedback/README.md) | Underactuation |
| 20 | [Motion state machine](projects/20_state_machine/README.md) | Behavior sequencing |
| 21 | [Parallel gripper control](projects/21_parallel_gripper/README.md) | Multiple prismatic joints |
| 22 | [Estimate actuator response](projects/22_motor_identification/README.md) | Simple system identification |
| 23 | [Inspect humanoid joints](projects/23_humanoid_inventory/README.md) | Robot model discovery |
| 24 | [Control a toy humanoid pose](projects/24_humanoid_pose/README.md) | Coordinated multi-joint PD control |
| 25 | [Language-to-action data prototype](projects/25_language_action_dataset/README.md) | Early VLA pipeline architecture |

## Fit with your broader stack

**This ZIP provides 25 executable MuJoCo/MJCF/C++ learning projects.** It does **not** install Isaac Lab, photorealistic Isaac Sim, ROS 2, or a pretrained Vision-Language-Action model. Those are substantial independent integrations. ROS 2 Jazzy on your laptop can be connected in a later course to publish `sensor_msgs/JointState` and accept validated commands.

Project 25 is a **rule-based language-command to joint-action dataset prototype**. Its purpose is to teach the action side of a VLA pipeline and produce labeled synthetic data; it is **not a learned VLA system**.

The toy humanoid models (projects 23–25) are **fixed-base articulated mannequins**; they don't balance, locomote or replicate real humanoid hardware. Projects 1–22 teach principles that lead toward realistic modeling and robot control.

## Verify pack structure

```bash
python3 scripts/validate_xml.py
find projects -name main.cpp | wc -l          # 25
find projects -name README.md | wc -l         # 25
```

## Troubleshooting

- **MuJoCo not importable:** Ensure `$HOME/workspaces/embedded-systems-lab/robotics/.venvs/mujoco/bin/python -c 'import mujoco'` succeeds. Or set `MUJOCO_PYTHON`.
- **Missing C++ headers:** Reinstall the complete `mujoco==4.0.1` package in the isolated environment and verify `.../site-packages/mujoco/include/mujoco/mujoco.h`.
- **Missing `.so` library:** Check the MuJoCo wheel, expected `libmujoco.so.4.0.1` in its Python package directory. The runner detects versioned `.so` files.
- **CMake fails:** `sudo apt install -y cmake ninja-build g++`.
- **Permission denied on `run.sh`:** `chmod +x run.sh projects/*/run.sh scripts/*.sh`.
- **Viewer fails:** The viewer uses graphical OpenGL; work in an X11/Wayland graphical login and test the native model load with `./run.sh` instead.
- **File not found:** Always execute through `./run.sh` so absolute `model.xml` paths are supplied.
- **ROS 2 Python incompatibility:** These lessons don't alter ROS's environment or Python packages; avoid activating both the ROS overlay and random Python venvs unless a future bridge needs them.

## License and sources

Educational code in this archive is MIT-licensed; third-party platforms retain their own licenses. Official references: [MuJoCo 4.0.1](https://mujoco.readthedocs.io/en/4.0.1/) and [ROS 2 Jazzy](https://docs.ros.org/en/jazzy/).

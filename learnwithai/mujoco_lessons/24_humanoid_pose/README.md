# Project 24 — Control a toy humanoid pose

**Topic:** Coordinated multi-joint PD control  
**Difficulty:** Intermediate+  
**Language:** C++17  
**Simulation engine:** MuJoCo 4.0.1 (headless/native API)  
**Model:** `model.xml` (MJCF)

## Learning objective

Control 8 joints using gravity feedforward and independent PD loops.

## Files

- `model.xml`: self-contained MJCF model for this experiment.
- `main.cpp`: complete native C++ example using MuJoCo's C API.
- `CMakeLists.txt`: standalone project build (uses shared helper from pack root).
- `run.sh`: executable project launcher.

## How to run (Ubuntu terminal)

From this project directory:

```bash
./run.sh
```

Or from the **course root**:

```bash
./run.sh 24
```

The launcher discovers the existing MuJoCo Python wheel in your `robotics/.venvs/mujoco` environment, configures CMake + Ninja, compiles C++17, and executes the program. It doesn't modify your ROS 2 installation. No command-line arguments required.

## What to observe

Control 8 joints using gravity feedforward and independent PD loops. Read the terminal output and compare values with the variables in `main.cpp`. You may inspect the MJCF model visually with MuJoCo's Python viewer:

```bash
~/workspaces/embedded-systems-lab/robotics/.venvs/mujoco/bin/python -m mujoco.viewer --mjcf=model.xml
```

The viewer loads **the MJCF model only**. It does not attach to the running C++ controller (these are separate processes).

## Exercise

Try symmetric or asymmetric arm poses and reduce gains.

## Notes and limitations

The fixed torso is anchored; this is not locomotion or balance control.

## Source references

- [MuJoCo 4.0.1 documentation](https://mujoco.readthedocs.io/en/4.0.1/)
- [MuJoCo MJCF XML reference](https://mujoco.readthedocs.io/en/4.0.1/XMLreference.html)
- [MuJoCo C API reference](https://mujoco.readthedocs.io/en/4.0.1/APIreference/index.html)

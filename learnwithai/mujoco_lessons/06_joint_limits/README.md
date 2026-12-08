# Project 06 — Joint limits and safety

**Topic:** Mechanical range limits  
**Difficulty:** Beginner  
**Language:** C++17  
**Simulation engine:** MuJoCo 4.0.1 (headless/native API)  
**Model:** `model.xml` (MJCF)

## Learning objective

Examine solver-enforced joint limits under sustained motor torque.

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
./run.sh 06
```

The launcher discovers the existing MuJoCo Python wheel in your `robotics/.venvs/mujoco` environment, configures CMake + Ninja, compiles C++17, and executes the program. It doesn't modify your ROS 2 installation. No command-line arguments required.

## What to observe

Examine solver-enforced joint limits under sustained motor torque. Read the terminal output and compare values with the variables in `main.cpp`. You may inspect the MJCF model visually with MuJoCo's Python viewer:

```bash
~/workspaces/embedded-systems-lab/robotics/.venvs/mujoco/bin/python -m mujoco.viewer --mjcf=model.xml
```

The viewer loads **the MJCF model only**. It does not attach to the running C++ controller (these are separate processes).

## Exercise

Change the limit to [-1,1] and observe the difference.

## Notes and limitations

Model limits are soft numerical constraints, not a substitute for hardware safety checks.

## Source references

- [MuJoCo 4.0.1 documentation](https://mujoco.readthedocs.io/en/4.0.1/)
- [MuJoCo MJCF XML reference](https://mujoco.readthedocs.io/en/4.0.1/XMLreference.html)
- [MuJoCo C API reference](https://mujoco.readthedocs.io/en/4.0.1/APIreference/index.html)

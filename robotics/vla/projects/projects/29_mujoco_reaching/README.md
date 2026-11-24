# Project 29 — MuJoCo MJCF closed-loop reaching

**Goal:** Run a real 2-axis sliding robot in the installed MuJoCo physics engine using position actuators, grounding a red target from synthetic camera pixels.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required. **Extra requirement:** MuJoCo Python package.

## How to run (from the extracted course root)

```bash
./run.sh 29
```

Or run from this project directory:

```bash
./run.sh
```

Requires MuJoCo 4.0.1 Python bindings. Runner looks for the preinstalled robotics/.venvs/mujoco interpreter.

## Expected behavior

Physics simulation completes near target; logs rollout.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Attach a simulated camera to the MJCF robot and replace the synthetic image with MuJoCo renderer output.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

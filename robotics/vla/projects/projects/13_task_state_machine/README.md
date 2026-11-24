# Project 13 — Execute a pick-place state machine

**Goal:** Execute the task plan against a 2D gripper simulation and verify that a red object moves to the drop zone.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 13
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Successful pick/place, gripper released.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Inject an invalid grasp before the robot has approached the target.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

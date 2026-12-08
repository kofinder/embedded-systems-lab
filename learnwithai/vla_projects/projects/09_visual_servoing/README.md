# Project 09 — Proportional visual servoing

**Goal:** Iteratively move a virtual end effector toward a detected object center with bounded position updates.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 09
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Position converges near the blue object.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Reduce the step size to 1 pixel and count how many control iterations are needed.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

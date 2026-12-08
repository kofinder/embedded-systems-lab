# Project 12 — Plan a pick-and-place instruction

**Goal:** Convert a grounded target into an explicit sequence of approach, grasp, transport and release steps.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 12
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

4 planning steps written to JSON.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Extend the planner with a safe “home” pose after release.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

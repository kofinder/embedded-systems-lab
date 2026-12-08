# Project 30 — End-to-end visual-language-action capstone

**Goal:** Execute a bounded synthetic pick-and-place episode: RGB image → color detector → language grounding → planner → gripper simulator → evaluation/logging.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 30
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Success=True for default red-ball pick-and-place; generates images and report.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Replace hand-written grounding with a real vision model, then revalidate all actions before simulation.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

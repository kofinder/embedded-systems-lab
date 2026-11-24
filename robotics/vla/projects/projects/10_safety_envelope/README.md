# Project 10 — Workspace bounds and emergency stop

**Goal:** Create a software stop latch and confirm it prevents further movement.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 10
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Out-of-bounds and post-stop actions rejected.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add a manual reset method with an explicit confirmation flag.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

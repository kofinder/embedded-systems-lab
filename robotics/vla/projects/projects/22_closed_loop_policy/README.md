# Project 22 — Use a learned policy in a feedback loop

**Goal:** Feed repeated observations to the trained softmax policy; update simulated end-effector position and stop at the target.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 22
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Robot moves toward a target using learned direction predictions.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Insert a 10-pixel camera measurement offset and quantify the final error.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

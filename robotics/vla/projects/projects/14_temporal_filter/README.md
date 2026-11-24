# Project 14 — Smooth noisy object detections

**Goal:** Use an exponential moving average on a noisy measured object center, compare mean absolute error.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 14
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Filtered estimate has lower mean error for this stationary target.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Try alpha=0.05 and alpha=0.9; discuss responsiveness versus noise.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

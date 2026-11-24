# Project 23 — DAgger-style expert correction

**Goal:** Add an expert-labeled set of challenging states, retrain and compare its held-out behavior. Educational approximation of dataset aggregation.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 23
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Compares original and updated accuracy without assuming improvement.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Collect states from the baseline policy itself rather than random near-goal states.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

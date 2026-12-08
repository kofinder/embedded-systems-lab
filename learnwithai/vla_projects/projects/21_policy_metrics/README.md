# Project 21 — Evaluate held-out policy predictions

**Goal:** Compute held-out accuracy, confidence and a confusion matrix for a toy learned policy.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 21
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Held-out accuracy and confusion JSON.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add class-wise precision/recall to identify which motion commands fail most.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

# Project 16 — Fuse two noisy camera measurements

**Goal:** Use inverse-variance weighting to combine independent noisy 2D object position estimates.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 16
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Fused positions outperform the noisier camera in this seeded example.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Try correlated noise and discuss why this weighting becomes overconfident.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

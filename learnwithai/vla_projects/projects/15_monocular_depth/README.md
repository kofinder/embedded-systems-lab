# Project 15 — Estimate distance from known object size

**Goal:** Apply the pinhole camera relationship to a known-size marker. This is not unconstrained depth estimation.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 15
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

The apparent size halves when estimated distance doubles.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Estimate distance uncertainty if the bounding box width is off by ±2 pixels.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

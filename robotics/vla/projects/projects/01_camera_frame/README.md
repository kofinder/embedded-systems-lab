# Project 01 — Build a simulated RGB camera frame

**Goal:** Construct a reproducible 80x60 synthetic RGB image with three colored objects, save it as PPM and store structured camera metadata.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 01
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

01_camera.ppm and 01_camera.json saved.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add a yellow object and expand the fixed color palette.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

# Project 02 — Color segmentation

**Goal:** Compute a binary mask for red pixels. Explain how per-pixel classification differs from object detection.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 02
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Prints red pixel count and writes a grayscale PGM mask.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Compare a mask generated for green with the red mask.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

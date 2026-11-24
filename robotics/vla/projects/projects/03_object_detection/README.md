# Project 03 — Connected-component object detection

**Goal:** Convert pixel masks into separate objects and bounding boxes using connected components.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 03
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

3 detections, annotation image, detection JSON.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Move two objects closer until their masks connect and inspect the result.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

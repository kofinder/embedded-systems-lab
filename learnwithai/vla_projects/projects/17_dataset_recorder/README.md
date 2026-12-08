# Project 17 — Record multimodal demonstrations

**Goal:** Generate reproducible records that pair images-derived object detections, language commands, robot state and expert actions.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 17
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Creates 240 synthetic demonstrations in JSONL.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Modify the generator so camera noise is logged alongside each frame.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

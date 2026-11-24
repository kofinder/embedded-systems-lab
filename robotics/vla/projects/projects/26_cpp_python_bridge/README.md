# Project 26 — Bridge Python policy to a C++ controller

**Goal:** Use a subprocess and explicit line protocol to send bounded planned actions to the native C++ controller.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 26
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Commands delivered to compiled C++ robot-controller emulator.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Make the Python side retry until C++ reports goal reached, not merely commanded.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

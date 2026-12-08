# Project 07 — Ground language in image detections

**Goal:** Resolve a text instruction into one visible object, with attributes and object location.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 07
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Three grounded command-to-object matches.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add two red balls and make the parser resolve “leftmost red ball”.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

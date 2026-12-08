# Project 18 — Validate dataset schemas and labels

**Goal:** Detect missing fields, invalid labels and incorrect feature sizes before using data for training.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 18
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Rejects exactly one deliberately corrupted record.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add an anomaly detector for duplicated IDs and invalid image dimensions.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

# Project 06 — Define and validate safe robot actions

**Goal:** Create an allowlisted action protocol and reject out-of-range, nonfinite or unexpected command values.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 06
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Three valid and three rejected commands.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add a maximum velocity field and test that invalid speeds are rejected.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

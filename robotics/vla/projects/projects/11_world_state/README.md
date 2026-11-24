# Project 11 — Track robot and object state

**Goal:** Run a bounded virtual robot toward an object, log its state and record the sequence.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 11
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

A trajectory JSON containing bounded positions.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Record a timestamp for each observation to model control-loop sampling.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

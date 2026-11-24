# Project 28 — Define an Isaac Lab action adapter

**Goal:** Convert a high-level requested pose into fixed-size clamped joint position targets. Dry-run only: no Isaac Lab simulation is started.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 28
```

Or run from this project directory:

```bash
./run.sh
```

This is an integration contract, not an executable Isaac Lab simulation. Refer to docs for matching your asset action manager.

## Expected behavior

Writes a dry-run joint target packet; no Isaac Sim or Isaac Lab runtime needed.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Connect this output to a robot-specific Isaac Lab action term and verify joint ordering.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

# Project 19 — Split data without episode leakage

**Goal:** Perform a deterministic train/validation/test split by episode ID, not by individual frame.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 19
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

No episode ID appears in two splits.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Change the split ratio to 80/10/10 and compare class balance.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

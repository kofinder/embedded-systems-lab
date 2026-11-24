# Project 20 — Train a tiny behavior-cloning policy

**Goal:** Use pure Python SGD to train a five-action softmax classifier from visual target coordinates and grounded text color.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 20
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Creates a small learned (not pretrained) action classifier.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Change the training epochs and learning rate; plot accuracy versus training iterations.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

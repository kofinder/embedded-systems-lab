# Project 05 — Parse robot instructions

**Goal:** Parse a controlled subset of language into typed intent, attributes and destination. Reject unsupported commands.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 05
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Parses five supported instructions, rejects one unknown.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add a grammar rule for “rotate left” without accidentally making “stop” movable.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

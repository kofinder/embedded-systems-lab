# Project 24 — Validate externally generated VLA actions

**Goal:** Wrap prospective LLM/VLA action outputs with strict JSON schema checks and rejection of unsafe/unrecognized commands.

**Language:** Python 3 standard library.
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 24
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

Two accepted and four rejected model-like outputs.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.py` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add a signed sequence number to protect against repeated stale control packets.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

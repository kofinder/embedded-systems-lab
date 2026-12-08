# 16 — Behavior cloning

**Goal:** Fit a linear policy to expert demonstrations using gradient descent.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/16_behavior_cloning/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 16`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/16_behavior_cloning/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A fitted policy that approximates a synthetic expert controller.

## Practice exercise

Separate training and test demonstrations to check overfitting.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

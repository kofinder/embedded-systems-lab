# 08 — Tabular Q-learning

**Goal:** Train a simple navigation policy without deep learning.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/08_q_learning/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 08`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/08_q_learning/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

The learned policy moves to the right-hand goal.

## Practice exercise

Add a penalty at cell 3 and inspect the updated Q table.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

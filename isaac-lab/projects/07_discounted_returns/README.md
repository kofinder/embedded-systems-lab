# 07 — Monte Carlo returns

**Goal:** Compute time-discounted reward-to-go for trajectories.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/07_discounted_returns/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 07`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/07_discounted_returns/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

Earlier actions receive future reward through discounting.

## Practice exercise

Compare gamma 0, 0.5 and 0.99 on the same reward sequence.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

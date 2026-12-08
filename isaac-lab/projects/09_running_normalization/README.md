# 09 — Online observation normalization

**Goal:** Apply Welford running mean and variance for RL observations.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/09_running_normalization/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 09`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/09_running_normalization/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

The resulting mean is near 2.0 and standard deviation near 0.5.

## Practice exercise

Normalize a two-element vector by maintaining two running estimators.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

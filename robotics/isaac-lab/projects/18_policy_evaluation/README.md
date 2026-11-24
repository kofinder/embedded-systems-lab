# 18 — Policy evaluation and baselines

**Goal:** Compare policy success, average rewards and action violations.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/18_policy_evaluation/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 18`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/18_policy_evaluation/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

Three policies compared on consistent safety and reward metrics.

## Practice exercise

Repeat five different random seeds and report a confidence interval.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

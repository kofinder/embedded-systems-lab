# 11 — Curriculum learning

**Goal:** Increase task difficulty based on measured success.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/11_curriculum_learning/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 11`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/11_curriculum_learning/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

Training difficulty changes in response to performance rather than time alone.

## Practice exercise

Use a rolling average of the last three epochs rather than one epoch.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

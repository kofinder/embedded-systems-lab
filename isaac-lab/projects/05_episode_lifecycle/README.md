# 05 — Episode resets and termination

**Goal:** Distinguish failure terminal states from time-limit truncation.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/05_episode_lifecycle/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 05`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/05_episode_lifecycle/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

Each episode explicitly marks terminated versus truncated.

## Practice exercise

Make the failure threshold smaller and compare episode lengths.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

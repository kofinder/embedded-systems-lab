# 04 — Reward engineering

**Goal:** Compose robot task rewards from tracking error, effort and smoothness.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/04_reward_design/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 04`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/04_reward_design/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A reward CSV containing each term rather than only the total.

## Practice exercise

Increase the effort penalty tenfold; explain the policy trade-off.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

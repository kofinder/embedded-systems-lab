# 13 — PPO clipping

**Goal:** Calculate surrogate objectives and show why PPO limits overly large policy updates.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/13_ppo_clip_objective/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 13`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/13_ppo_clip_objective/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

Separate raw and clipped surrogate terms, not a full PPO trainer.

## Practice exercise

Compare clipping ranges 0.1 and 0.3 for negative advantages.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

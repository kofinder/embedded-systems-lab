# 15 — RL rollout collection

**Goal:** Store transitions with action, observation, reward and terminal flags.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/15_rollout_buffer/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 15`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/15_rollout_buffer/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A JSONL trajectory dataset suitable for teaching buffer mechanics.

## Practice exercise

Track episode IDs and distinguish terminal observations from reset observations.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

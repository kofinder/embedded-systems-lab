# 12 — Batched environment simulation

**Goal:** Step many independent environments and compute mean rewards.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/12_parallel_envs/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 12`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/12_parallel_envs/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A reward curve from 16 simulated pendulums, independent of Isaac Lab GPU batching.

## Practice exercise

Change the batch size to 64 and compare the results.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

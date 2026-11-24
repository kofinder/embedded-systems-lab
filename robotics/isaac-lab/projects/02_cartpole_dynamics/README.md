# 02 — Cartpole dynamics

**Goal:** Numerically integrate a physical cartpole model with gravity.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/02_cartpole_dynamics/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 02`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/02_cartpole_dynamics/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A trajectory CSV showing cart displacement and pole angle.

## Practice exercise

Reduce the timestep from 0.02 to 0.005 and compare numerical behavior.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

# 03 — PD joint controller

**Goal:** Control a one-degree-of-freedom simulated robot motor.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/03_pd_joint_control/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 03`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/03_pd_joint_control/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A PD trace showing convergence to about 0.7 radians.

## Practice exercise

Compare P-only with PD control and measure overshoot.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

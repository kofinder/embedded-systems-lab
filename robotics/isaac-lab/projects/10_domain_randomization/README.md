# 10 — Domain randomization

**Goal:** Generate reproducible variations of friction, mass and motor gain.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/10_domain_randomization/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 10`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/10_domain_randomization/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

40 deterministic episode configurations for sim-to-real robustness testing.

## Practice exercise

Add gravity variation and clamp all values to physically plausible ranges.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

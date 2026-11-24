# 17 — REINFORCE policy gradient

**Goal:** Train a tiny stochastic policy with episodic Monte Carlo gradient updates.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/17_reinforce_policy_gradient/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 17`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/17_reinforce_policy_gradient/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A trained stochastic policy for a one-step decision, not full PPO.

## Practice exercise

Experiment with a higher learning rate and with no baseline.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

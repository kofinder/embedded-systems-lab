# 01 — Markov Decision Processes

**Goal:** Represent states, actions, rewards and transition probabilities.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** Python 3.10+ only (no third-party Python packages).

## Run

From the extracted course root:

```bash
python3 projects/01_mdp_transitions/main.py
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 01`.

## Source

- `main.py` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/01_mdp_transitions/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A JSON file with valid stochastic transitions and rewards.

## Practice exercise

Add a retreat action and ensure every probability distribution sums to one.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

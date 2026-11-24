# 28 — Humanoid dynamics smoke test

**Goal:** Discover a supported humanoid task and step it without an RL policy.

**Runs on:** Your Ubuntu laptop with Isaac Lab 3.0 + Newton; NVIDIA CUDA is required.

**Prerequisites:** Installed Isaac Lab 3.0 source checkout and uv; some projects require Newton/CUDA, and #30 requires a larger remote NVIDIA GPU.

## Run

From the extracted course root:

```bash
./run.sh 28
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 28`.

## Source

- `isaac_lab.sh` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/28_humanoid_zero_agent/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

A small humanoid task if installed and compatible with Newton; the script checks the registry before launch.

## Practice exercise

Try --viz newton_gl and study what the robot does under gravity.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

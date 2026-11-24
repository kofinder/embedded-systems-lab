# 24 — PPO training via RSL-RL

**Goal:** Train Cartpole with a small, bounded training job.

**Runs on:** Your Ubuntu laptop with Isaac Lab 3.0 + Newton; NVIDIA CUDA is required.

**Prerequisites:** Installed Isaac Lab 3.0 source checkout and uv; some projects require Newton/CUDA, and #30 requires a larger remote NVIDIA GPU.

## Run

From the extracted course root:

```bash
./run.sh 24
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 24`.

## Source

- `isaac_lab.sh` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/24_train_cartpole/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

RSL-RL writes training metrics and checkpoints into Isaac Lab logs/. Five iterations are a smoke test, not a converged policy.

## Practice exercise

Run 20 training iterations and compare reward curves.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

# 25 — Replay a learned policy

**Goal:** Load the latest RSL-RL Cartpole checkpoint and visualize it.

**Runs on:** Your Ubuntu laptop with Isaac Lab 3.0 + Newton; NVIDIA CUDA is required.

**Prerequisites:** Installed Isaac Lab 3.0 source checkout and uv; some projects require Newton/CUDA, and #30 requires a larger remote NVIDIA GPU.

## Run

From the extracted course root:

```bash
./run.sh 25
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 25`.

## Source

- `isaac_lab.sh` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/25_play_checkpoint/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

Interactive Newton GL viewer. Run Project 24 first; play exits when you close viewer or press Ctrl+C.

## Practice exercise

Compare behavior after 5 and 100 training iterations.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

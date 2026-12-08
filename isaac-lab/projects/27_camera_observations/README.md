# 27 — Newton camera observations

**Goal:** Run a camera-enabled Cartpole task with RGB sensor rendering.

**Runs on:** Your Ubuntu laptop with Isaac Lab 3.0 + Newton; NVIDIA CUDA is required.

**Prerequisites:** Installed Isaac Lab 3.0 source checkout and uv; some projects require Newton/CUDA, and #30 requires a larger remote NVIDIA GPU.

## Run

From the extracted course root:

```bash
./run.sh 27
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 27`.

## Source

- `isaac_lab.sh` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/27_camera_observations/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

Camera-capable Newton task smoke test. If your task registry exposes a different camera ID, update the --task flag.

## Practice exercise

Inspect the camera observation shapes and reduce the number of cameras for VRAM use.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

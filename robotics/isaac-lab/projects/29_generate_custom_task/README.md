# 29 — Generate an external Isaac Lab project

**Goal:** Use NVIDIA’s official task-template generator instead of copying internal framework classes.

**Runs on:** Your Ubuntu laptop with Isaac Lab 3.0 + Newton; NVIDIA CUDA is required.

**Prerequisites:** Installed Isaac Lab 3.0 source checkout and uv; some projects require Newton/CUDA, and #30 requires a larger remote NVIDIA GPU.

## Run

From the extracted course root:

```bash
./run.sh 29
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 29`.

## Source

- `isaac_lab.sh` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/29_generate_custom_task/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

An independently installable Isaac Lab task project outside of third_party/IsaacLab.

## Practice exercise

Inspect task registration and modify the Cartpole reward in the generated package.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

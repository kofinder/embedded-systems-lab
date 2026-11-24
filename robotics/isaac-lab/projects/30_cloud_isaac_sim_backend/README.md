# 30 — Isaac Lab with full Isaac Sim (cloud)

**Goal:** Run the same task with Isaac Sim PhysX on a compatible RTX workstation.

**Runs on:** Compatible cloud/workstation with full Isaac Sim (not the RTX 3050 laptop).

**Prerequisites:** Installed Isaac Lab 3.0 source checkout and uv; some projects require Newton/CUDA, and #30 requires a larger remote NVIDIA GPU.

## Run

From the extracted course root:

```bash
./run.sh 30
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 30`.

## Source

- `isaac_lab.sh` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/30_cloud_isaac_sim_backend/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

An Isaac Sim PhysX workflow, not safe to run on your 6 GB RTX 3050. Requires a supported remote system.

## Practice exercise

Compare physics, initialization time, and memory usage between Newton and Isaac Sim PhysX.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

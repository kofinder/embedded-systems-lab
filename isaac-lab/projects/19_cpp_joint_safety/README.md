# 19 — C++ action safety controller

**Goal:** Bound torque and position actions before they reach a robot interface.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** g++ with C++17; no Isaac Lab dependency for this project.

## Run

From the extracted course root:

```bash
./run.sh 19
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 19`.

## Source

- `main.cpp` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/19_cpp_joint_safety/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

The controller clamps 2.1 rad to 1.57 rad and 6 Nm to 3 Nm.

## Practice exercise

Test NaN inputs, saturation, and a torque-rate limiter.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

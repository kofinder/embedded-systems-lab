# 20 — C++ linear policy inference

**Goal:** Load a learned policy from a text file and infer an action with bounds.

**Runs on:** Your Ubuntu laptop, without Isaac Lab.

**Prerequisites:** g++ with C++17; no Isaac Lab dependency for this project.

## Run

From the extracted course root:

```bash
./run.sh 20
```

Or run any example from any directory using `PATH_TO_COURSE/run.sh 20`.

## Source

- `main.cpp` — read the comments, run it, then experiment.
- Output artifacts are stored under `outputs/20_cpp_policy_inference/` for offline projects, or Isaac Lab's standard `logs/` directory for training.

## What you should observe

C++ loads three coefficients and produces a bounded joint action.

## Practice exercise

Copy coefficients from Project 16 into weights.txt and compare actions.

## Common mistake

Do not confuse an offline algorithm demonstration with a trained Isaac Lab robot. Projects 01–20 teach algorithms independently; Isaac Lab is launched by projects 21–30. Do not deploy policies to physical actuators without calibration, bounded commands, watchdogs and a safety test plan.

# Project 30: End-to-end simulated language-to-action task

**Track:** ISAAC SIM 6.2 / supported RTX machine required  
**Goal:** Use a deterministic instruction parser and position command to move a robot proxy.

## Run

From the extracted course root:

```bash
./run.sh 30
```

**Backend:** Isaac Sim python.sh. Run this through a compatible Isaac Sim 6.2 installation or on a remote RTX workstation. On the user’s RTX 3050 6 GB laptop, the official minimum requirements are NOT met. The scene is scripted but this lesson has not been executed in the authoring container.

## Files

- `main.py`: Complete source for this lesson.
- `README.md`: This run guide.
- `../../coursekit/`: Shared, readable helpers for setup, USD/physics and output management.
- `../../outputs/30_vla_task_pipeline/`: Files generated when the lesson is run (scene, logs, etc.).

## How to study

Read the `main.py` file, run it, inspect generated outputs, change ONE variable and rerun. For Isaac Sim projects, inspect `outputs/30_vla_task_pipeline/scene.usda` in the Isaac Sim editor.

**Exercise:** Replace the rule policy with a validated model-action interface, then test safety limits. This model is kinematic, not an actuated mobile base.

## Expected result

Use a deterministic instruction parser and position command to move a robot proxy. The script prints output paths. Exact GPU rendering and dynamics results require an Isaac Sim runtime. No real robot motors are commanded.

## Troubleshooting

- If an Isaac Sim lesson fails at `from isaacsim import SimulationApp`, invoke it with Isaac Sim's `python.sh`, not system Python.
- If renderer initialization fails or reports insufficient VRAM, use a supported cloud/workstation GPU; do not force this onto the RTX 3050 6 GB.
- Keep `ROS_DISTRO=jazzy` and the ROS 2 runtime consistent when trying Project 28.

Docs: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/

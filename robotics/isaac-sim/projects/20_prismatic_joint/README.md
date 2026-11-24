# Project 20: Prismatic physics joint

**Track:** ISAAC SIM 6.2 / supported RTX machine required  
**Goal:** Add a linear joint between an anchor and a sliding body.

## Run

From the extracted course root:

```bash
./run.sh 20
```

**Backend:** Isaac Sim python.sh. Run this through a compatible Isaac Sim 6.2 installation or on a remote RTX workstation. On the user’s RTX 3050 6 GB laptop, the official minimum requirements are NOT met. The scene is scripted but this lesson has not been executed in the authoring container.

## Files

- `main.py`: Complete source for this lesson.
- `README.md`: This run guide.
- `../../coursekit/`: Shared, readable helpers for setup, USD/physics and output management.
- `../../outputs/20_prismatic_joint/`: Files generated when the lesson is run (scene, logs, etc.).

## How to study

Read the `main.py` file, run it, inspect generated outputs, change ONE variable and rerun. For Isaac Sim projects, inspect `outputs/20_prismatic_joint/scene.usda` in the Isaac Sim editor.

**Exercise:** Try changing the prismatic axis to X.

## Expected result

Add a linear joint between an anchor and a sliding body. The script prints output paths. Exact GPU rendering and dynamics results require an Isaac Sim runtime. No real robot motors are commanded.

## Troubleshooting

- If an Isaac Sim lesson fails at `from isaacsim import SimulationApp`, invoke it with Isaac Sim's `python.sh`, not system Python.
- If renderer initialization fails or reports insufficient VRAM, use a supported cloud/workstation GPU; do not force this onto the RTX 3050 6 GB.
- Keep `ROS_DISTRO=jazzy` and the ROS 2 runtime consistent when trying Project 28.

Docs: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/

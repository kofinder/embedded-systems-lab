# Project 09: VLA observation/action dataset

**Track:** LOCAL / no Isaac Sim needed  
**Goal:** Create a small JSONL demonstration dataset with explicit units and action schema.

## Run

From the extracted course root:

```bash
./run.sh 09
```

**Backend:** python3. The script generates outputs without using NVIDIA Kit, USD Python bindings or an RTX GPU.

## Files

- `main.py`: Complete source for this lesson.
- `README.md`: This run guide.
- `../../coursekit/`: Shared, readable helpers for setup, USD/physics and output management.
- `../../outputs/09_vla_dataset/`: Files generated when the lesson is run (scene, logs, etc.).

## How to study

Read the `main.py` file, run it, inspect generated outputs, change ONE variable and rerun. For Isaac Sim projects, inspect `outputs/09_vla_dataset/scene.usda` in the Isaac Sim editor.

**Exercise:** Add a second episode where the object starts on the left.

## Expected result

Create a small JSONL demonstration dataset with explicit units and action schema. The script prints output paths. Exact GPU rendering and dynamics results require an Isaac Sim runtime. No real robot motors are commanded.

## Troubleshooting

- If an Isaac Sim lesson fails at `from isaacsim import SimulationApp`, invoke it with Isaac Sim's `python.sh`, not system Python.
- If renderer initialization fails or reports insufficient VRAM, use a supported cloud/workstation GPU; do not force this onto the RTX 3050 6 GB.
- Keep `ROS_DISTRO=jazzy` and the ROS 2 runtime consistent when trying Project 28.

Docs: https://docs.isaacsim.omniverse.nvidia.com/6.2.0/

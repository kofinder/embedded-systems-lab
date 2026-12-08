# Project 10 — MuJoCo and ONNX integration

## Run
Uses your existing `.venvs/mujoco` to locate its packaged C API headers/library. No viewer or GPU required.
```bash
./run.sh
```
If that environment does not exist, create it with `python3 -m venv "$ROBOT_WS/.venvs/mujoco"` (after sourcing ../env.sh), then install mujoco there. Alternatively set `MUJOCO_ROOT` to an official native distribution and `MUJOCO_LIBRARY` to the exact .so path. Both headers and library must match. See https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html.

Expected: final slider position and velocity magnitude below .05, `PASS`, `trajectory.csv`. Simple 1 kg carriage, force clipped to [-1,1], analytic PD encoded in ONNX; no reinforcement learning claim. Policy at 50 Hz, physics at 500 Hz. Optional plot: `source ../env.sh; "$ONNX_PYTHON" python/plot.py` if matplotlib is installed. Exercise: change gains or policy rate and observe stability in simulation only.

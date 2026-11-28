# Project 11 — Isaac Lab policy deployment

## Offline smoke test (no Isaac Sim needed)
```bash
./run.sh
```
Expected two action values, Python parity and C++ parity PASS. The generated demo is a synthetic feed-forward policy, NOT a pretrained or exported Isaac Lab robot. No action is sent to motors.

## Export and validate your own trained policy
Use your existing Isaac Lab environment, not the ONNX venv. In a separate terminal:
```bash
cd "$HOME/workspaces/embedded-systems-lab/robotics/third_party/IsaacLab"
./isaaclab.sh -p scripts/reinforcement_learning/rsl_rl/play.py --help
```
For Isaac Lab 2.x RSL-RL checkouts that support this script, a typical example is:
```bash
./isaaclab.sh -p scripts/reinforcement_learning/rsl_rl/train.py --task Isaac-Cartpole-v0 --headless --num_envs 64
./isaaclab.sh -p scripts/reinforcement_learning/rsl_rl/play.py --task Isaac-Cartpole-v0 --num_envs 1 --checkpoint /absolute/path/to/model.pt --headless
```
The checkpoint path comes from your training logs. Check your installed release, task IDs, flags and exporter behavior; not all workflows export ONNX. Isaac Lab 3.x may use `uv run isaaclab play` instead: consult your checkout's documentation. Look for `exported/policy.onnx` in the run directory, or use your version's `isaaclab_rl.rsl_rl.export_policy_as_onnx` API with the actual policy and normalizer. Keep the training environment's task/physics configuration unchanged.

In the play loop, capture the actual tensor at the exported policy input boundary and the corresponding output BEFORE action scaling/clamping. Import `python/record_reference.py` from this project by adding its directory to Python's import path. Call `record_reference(observation, action, "/absolute/path/to/reference")` at that point (both tensors shape [batch,features]). Use the same normalization as the exported graph; avoid double normalization. This integration point depends on your chosen runner and model architecture.

Then in this project folder:
```bash
./run.sh /absolute/path/to/policy.onnx /absolute/path/to/reference/obs.txt /absolute/path/to/reference/expected.txt
```
The validator supports a single FP32 [1,N] input and single FP32 [1,M] output (dynamic batch allowed). Recurrent/multi-input policies require additional state inputs and changes to the validator. Collect multiple representative observations and repeat. Record observation order, units, scaling, history, action order, gains, control rate, joint limits and model version separately; parity alone does not validate physical deployment. Proceed to sim-to-sim and safety tests before hardware.

References: https://isaac-sim.github.io/IsaacLab/v2.3.0/source/api/lab_rl/isaaclab_rl.html and https://isaac-sim.github.io/IsaacLab/main/source/how-to/policy_inference_in_usd.html

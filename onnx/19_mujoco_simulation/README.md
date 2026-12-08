<!-- Phase 19 | Folder: 19_mujoco_simulation | Model: mujoco_simulation.onnx -->

# Phase 19 — ONNX + MuJoCo

## WHAT / WHY / WHEN / WHERE / HOW
Run a deterministic joint policy inside a physics simulator. Learn closed-loop observation/action contracts before deploying learned policies. Use for simulation-only robotics experiments. MuJoCo advances physics; ONNX Runtime evaluates a policy once per control interval. No real robot connection, ROS bridge, camera inference, or reinforcement learning training is implemented.

## Architecture
`data/robot.xml` is the MJCF description: one hinge, one capsule, one torque motor, zero gravity, joint range ±1.5 rad, motor input ±2, gear 1. `mjModel` holds configuration; `mjData` contains changing state. The XML explicitly uses radians. With gear 1, the motor control corresponds to joint torque in N·m. Joint and actuator limits in a simulator are not hardware safety guarantees.

Observation FLOAT32 [1,3] = [q (rad), velocity (rad/s), target (rad)]. Output FLOAT32 [1,1] = torque (N·m). The model is MatMul with W=[-4,-1,4]^T followed by Clip [-2,2], IR 8, opset 13. The target is constant per run. The independent PD reference is clip(4*(target-q)-velocity,-2,2). For q=0, v=0, target=.7 the action is 2; at q=.5, v=1, target=.5 the action is -1. At equilibrium the action is zero.

Physics timestep 0.002 s (500 Hz simulated); policy every five physics steps (100 Hz simulated), 300 decisions / 1500 steps / 3 s simulated time. Hold the last action between decisions. This is not a wall-clock real-time loop. Simulation starts at zero position and velocity. Reject nonfinite observations/actions and target magnitude >1 rad; reject |q|>1.6 rad at policy boundaries. These checks are educational only and do not ensure collision avoidance or hardware safety. An exception stops the simulated run. The policy output must match the independent reference within 1e-5 absolute/relative. Final tracking error must be ≤0.03 rad (a proposed acceptance criterion, not yet tested with MuJoCo here).

## Setup
Extract `19_mujoco_simulation/` into the existing `robotics/onnx/` directory. Back up local edits. Existing common infrastructure is unchanged. Python dependencies installed by `make setup` include MuJoCo 3.x. For C++ obtain a matching native SDK from https://github.com/google-deepmind/mujoco/releases and unpack it into a directory containing include/mujoco/mujoco.h and lib/libmujoco.so (Linux). Use matching Python/native versions for trajectory parity. No display required. Native SDK is separate from pip installation.

```sh
make setup
make generate
make inspect
make run MODE=python
make build MUJOCO_ROOT=/absolute/path/to/mujoco-sdk
make run MODE=cpp
make test
../../.venvs/onnx/bin/python src/compare_results.py
```
Use `ONNXRUNTIME_ROOT=/path/to/sdk` if needed. If switching native SDKs delete the CMake build directory first (regenerate model if using make clean). CMake caches the MuJoCo path. Use `SIM_TARGET=-0.5 make run` for another target; run both languages with the same target before comparing. CTest uses the default environment. `make clean` deletes model and build output.

## Verify
Independent tests: `../../.venvs/onnx/bin/python src/test_policy.py`; `g++ -std=c++17 -Wall -Wextra -pedantic src/test_policy.cpp -o /tmp/policy_test && /tmp/policy_test`. Both passed in packaging environment. Actual MuJoCo/ORT inference and native linking not tested because dependencies absent. No trajectory or latency results supplied as measured. CSVs in build/simulation_artifacts/python.csv and cpp.csv contain pre-step time, q, v, target, action for each decision; final state printed separately. compare_results.py checks 300 rows, time and target tolerance 1e-8, state/action tolerance 2e-4 absolute/relative. Median inference latency excludes first 10 calls, physics and CSV logging; Python/C++ API overhead differs. Different MuJoCo builds can change trajectories. To plot locally use any CSV plotting utility; plot q and target versus time and action on a separate axis. 

## Experiments
1. Run independent tests. 2. Inspect MJCF joint axis and limits. 3. Calculate PD action manually. 4. Inspect MatMul and Clip. 5. Run Python simulation. 6. Run C++ simulation. 7. Compare CSVs. 8. Change SIM_TARGET to -0.5. 9. Test target 2 (reject). 10. Inspect saturated actions. 11. Change damping in XML and compare tracking. 12. Change policy gains in both reference implementations and generator, regenerate. 13. Change physics steps per decision in both applications and update duration/acceptance assumptions. 14. Compare median inference timing (not real-time guarantee). 15. Design a future observation vector with camera features; do not connect to real actuators.

## Knowledge questions
1. What distinguishes mjModel and mjData? 2. What is MJCF? 3. Why use radians? 4. What does gear 1 mean? 5. Why distinguish physics and policy rates? 6. Why reuse sessions? 7. What causes saturation? 8. What does derivative feedback do? 9. Why is parity not proof of physical safety? 10. How would a learned policy differ from this PD graph?

## References
- https://mujoco.readthedocs.io/en/stable/APIreference/APIfunctions.html
- https://mujoco.readthedocs.io/en/stable/XMLreference.html
- https://onnxruntime.ai/docs/

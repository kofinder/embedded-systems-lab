<!-- Phase 22 | Folder: 22_intelligent_robot | Model: intelligent_robot.onnx -->

# Phase 22 — Intelligent Robot | ONNX capstone

## WHAT / WHY / WHEN / WHERE / HOW
WHAT: a small, instruction-conditioned closed-loop robotics system.
WHY: verify the interfaces between perception, semantics, policy inference, validation and physics independently.
WHEN: before replacing educational modules with production perception or action models.
WHERE: simulation-only embedded robotics learning, not physical robot control.
HOW: generate a synthetic RGB strip, extract exact-color masks, encode a supported instruction, fuse with joint state, infer a normalized action, validate it, step physics and check completion.

## Architecture and scope
This lab uses the Phase 21 policy architecture and deterministic training recipe, copied into `training.py` so that other labs are not modified. Phase 19 MJCF is reused. This is a self-contained educational capstone, not a combined deployment of all pretrained models from Phases 12–15 and 20. It contains no CLIP, YOLO, metric depth, real camera, ROS 2 bridge, Isaac Sim, accelerator benchmarking or hardware actuator interface. Exact color matching is not a learned detector or segmentation model. Restricted two-command selection is not a general VLM. The learned action head is a minimal VLA-style policy, not OpenVLA.

```
synthetic RGB [1,21,3] UINT8 -> exact red/blue masks [1,2,21] FP32
instruction -> one-hot [1,2] FP32
joint state -> [1,2] FP32
              -> ONNX policy -> [1,1] FP32 normalized action
              -> validate -> torque (N m) -> physics -> feedback
```

The image is generated from a task's marker positions, not rendered from MuJoCo. It deliberately tests visual target swapping. Spatial locations are discrete angles from -1 to +1 rad; these are not depth measurements. The policy uses weighted grid coordinates, one-hot selection and a learned linear head. The expert target is `clip(2*(target-q)-0.5*v,-1,1)`. Training uses 4096 synthetic examples, 1024 held-out examples, 600 Adam updates, seeds 42/123/456. Normalized action is decoded to torque by multiplying by 2. Model export uses the modern PyTorch exporter, requested opset 18. Model I/O is fixed batch 1. Runtime does not import training or PyTorch.

## Install and execute
Extract `22_intelligent_robot/` into `~/workspaces/embedded-systems-lab/robotics/onnx/`. Existing `common/` remains unchanged. Back up any local folder with the same name before extraction.

```
cd ~/workspaces/embedded-systems-lab/robotics/onnx/22_intelligent_robot
make reference
```
Reference mode uses NumPy, C++17, the expert formula and an explicitly simplified numerical plant (inertia 0.12, damping 0.15), not ONNX or MuJoCo. It can run before installing extra dependencies. Override `ONNX_PYTHON` if needed. For actual trained PyTorch reference-plant testing: `../../.venvs/onnx/bin/python src/test_learned.py`.

Full mode:
```
make setup
make generate
make inspect
make run MODE=python
make build MUJOCO_ROOT="$PWD/../../third_party/mujoco"
make run MODE=cpp
make test
../../.venvs/onnx/bin/python src/compare_results.py
```
`make generate` trains locally and exports the model. There is no pretrained checkpoint download. Setup may need internet to install dependencies. Use matching native/Python MuJoCo versions. Native SDK needs include/mujoco/mujoco.h and lib/libmujoco.so, and the existing ONNX Runtime SDK. Use a clean build directory when switching SDKs. `make run` executes both full modes; missing libraries fail rather than falling back. Use `make reference` explicitly for reference mode. The standard CTest suite includes actual native simulation and arithmetic/reference tests.

## Task state and acceptance
The runner validates each observation, predicts, validates output, steps, then verifies completion. This is a synchronous episode loop, not a separately implemented asynchronous state machine. Success requires position error <=0.03 rad and absolute velocity <=0.05 rad/s for ten consecutive decisions. Maximum 300 decisions (3 simulated seconds); timeout test deliberately permits only one. 5 steps per 10 ms decision, 2 ms physics timestep. All exits zero simulated control; this is NOT a physical emergency stop or safety-rated controller. Exceptions during an episode produce FAULT and terminate that episode. Initialization failures terminate the application. The task summary distinguishes expected faults from unexpected failures. No physical commands are sent.

| Scenario | Expected | Purpose |
|---|---|---|
| red | SUCCESS | select -0.7 rad |
| blue | SUCCESS | select +0.7 rad |
| swapped | SUCCESS | red moved to +0.7 rad |
| missing | FAULT | remove red marker at decision 10 |
| unknown | FAULT | reject unsupported command before action |
| timeout | TIMEOUT | enforce one-decision test budget |

Python also tests nonfinite action, state and duplicate markers. Full model outputs must have shape [1,1], FP32, finite, within [-1,1] up to 1e-5 rounding allowance. Observation position bounded to +/-1.5 rad and velocity to +/-20 rad/s. The checks are educational, not production safety guarantees.

## VERIFY
`build/capstone_artifacts/{reference,mujoco}/` holds per-task CSV trajectories and language-specific summary CSVs. Rows are pre-step time, q, v, target, applied torque; summary records final post-step state and terminal status. Compare results with `src/compare_results.py --reference` or without flag for MuJoCo. Exact status and row counts, numeric tolerance 2e-4 absolute/relative. Small physics/runtime differences can change the settling step; inspect logs rather than hiding a mismatch. Reference mode is not a substitute for full execution.

Packaging verification: eight pipeline tests, three Phase 21 training tests, actual learned PyTorch reference-plant episodes, standalone C++ reference build, six cross-language reference trajectories. Measured held-out MSE 8.6514692e-6. Actual ONNX export, ORT inference, native MuJoCo build and MuJoCo trajectories were not verified because those dependencies are unavailable here. No model binary or fabricated benchmark is included.

## EXPERIMENT — 15 exercises
1. Inspect RGB layout and color order.
2. Print masks and marker locations.
3. Swap targets, preserve instruction.
4. Change instruction, preserve image.
5. Remove a marker; verify FAULT.
6. Add a duplicate marker; verify rejection.
7. Try unknown instruction.
8. Inject NaN action; verify no step.
9. Compare expert and trained predictions.
10. Inspect model operators and I/O in Netron.
11. Compare reference trajectories.
12. Compare actual MuJoCo trajectories after installing dependencies.
13. Change settling threshold consistently in both languages.
14. Investigate timeout and log final state.
15. Design stamped ROS 2 observation/result messages and adapters for real camera perception; do not publish actuator commands.

## Knowledge questions
1. Why separate perception and policy?
2. Why are masks not RGB images?
3. How does one-hot language select a target?
4. Why does swapping markers test visual dependence?
5. Why distinguish held-out loss from task success?
6. What is the difference between physics and policy frequency?
7. Why reject nonfinite inputs and outputs?
8. Why is zero torque not a physical emergency stop?
9. Why can't relative depth directly give metric robot coordinates?
10. What additional validation is needed before integrating a real VLM/VLA or physical robot?

## Next engineering stage
Replace exact-color masks with the Phase 13/14 perception adapters, add calibrated metric depth if needed, use Phase 20 semantic matching for target selection, add stamped ROS 2 messages from Phase 18 and test learned policies in simulation. Measure latency and accuracy before quantization or hardware acceleration. Keep the robot control system independent of model inference. Documentation: https://onnxruntime.ai/docs/get-started/with-python.html and https://mujoco.readthedocs.io/en/stable/programming/simulation.html .

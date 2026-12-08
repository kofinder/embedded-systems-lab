<!-- Phase 21 | Folder: 21_vla_integration | Model: vla_integration.onnx -->

# Phase 21 — ONNX + VLA integration

## WHAT / WHY / WHEN / WHERE / HOW
A compact instruction-conditioned visuomotor policy learns an action from a synthetic image, a restricted language command and proprioception. This teaches behavior cloning and ONNX deployment before attempting foundation models. Use in a simulated joint task only. No external pretrained weights or camera rendering are required.

## Architecture and contracts
The 1-D image has two channels (red and blue), each with one active pixel in 21 bins spanning -1 to +1 radians. Image [1,2,21], language [1,2] (one-hot encoding of exactly `move to red` or `move to blue`), state [1,2] (position radians, velocity radians/sec) and action [1,1] are all FP32. Fixed coordinate readout multiplies each channel by the grid and sums; language gates the selected coordinate. Concatenate state and selected coordinate, apply a learned bias-free linear head, then Clip to [-1,1]. Decode by multiplying by 2 N m. Only the three head weights are learned; the image and language encoders and fusion are hand-designed. This is a toy multimodal policy, not OpenVLA, CLIP, a general language model, or a real camera system.

## Training
Generate 4096 independent synthetic expert examples with seed 123 and 1024 held-out examples with seed 456. Randomize both distinct marker positions, command and state. Teacher: clip((4*(target-q)-v)/2,-1,1). Train full-batch Adam, learning rate .03, 600 updates, torch seed 42, one CPU thread. Require held-out MSE <= 1e-5. Tested here: MSE 8.651469e-6, weights [-1.983945,-0.496358,1.984457]. Results can vary with versions. These are independent state-action examples, not recorded human demonstrations or full expert trajectories. No RL reward or environment rollouts are used for training.

## Install / run
Extract into robotics/onnx, alongside common. Back up existing files first. Use your shared ONNX Python venv. Install CPU torch in that environment if needed (pip install torch --index-url https://download.pytorch.org/whl/cpu). Then:

```sh
make setup
make generate
make inspect
make run MODE=python
make build MUJOCO_ROOT="$PWD/../../third_party/mujoco"
make run MODE=cpp
make test
../../.venvs/onnx/bin/python src/compare_results.py
```

Use matching native and Python MuJoCo versions. Native SDK must contain include/mujoco/mujoco.h and lib/libmujoco.so. ONNX Runtime SDK remains in shared location or override ONNXRUNTIME_ROOT. Export uses modern torch.onnx exporter, opset 18 requested, actual IR preserved. Model is generated locally, not included. CPU only. No display needed.

## Simulation and verification
Reuse a standalone copy of Phase 19 MJCF: single hinge, gravity disabled, 2 ms physics step, torque limit +/-2. Each episode starts at zero and runs 300 decisions, five physics steps each (3 simulated seconds). Markers fixed at bins 3 and 17, corresponding to -0.7 and +0.7 rad. Run both commands from reset. Policy never receives target directly in state; target is decoded from image and instruction inside model. Target in CSV is for evaluation only. Check final absolute position error <= .03 rad. Validate finite observations and bounded action before stepping. Both Python and C++ save pre-step time,q,v,target,torque in build/vla_artifacts/{python,cpp}_{red,blue}.csv. compare_results checks every row with atol/rtol 2e-4. These acceptance criteria are educational, not safety certification. Real dynamics, collisions, camera calibration, language ambiguity and actuator interfaces are outside scope. No physical robot commands.

## Independent tests
```sh
../../.venvs/onnx/bin/python src/test_policy.py
g++ -std=c++17 -Wall -Wextra -pedantic src/test_policy.cpp -o /tmp/vla_test
/tmp/vla_test
```
Python tests encoding, invalid input and training with swapped marker positions. C++ tests encoding and action checks. Both passed in packaging environment. Actual ONNX export/inference and MuJoCo execution/native build untested because dependencies absent. No measured trajectories or latency claimed.

## Experiments
1. Calculate tensor shapes and memory.
2. Inspect image markers in observe().
3. Swap red and blue marker locations in the independent test.
4. Switch instruction with fixed image/state.
5. Calculate target from grid and one-hot command manually.
6. Calculate expert action manually.
7. Run training and examine learned weights.
8. Compare training and held-out seeds; investigate leakage.
9. Reduce training updates and examine error.
10. Inspect exported ONNX graph in Netron.
11. Run both simulated episodes in Python.
12. Run both episodes in C++.
13. Compare CSV traces and plot q versus time.
14. Test invalid instruction and NaN action rejection.
15. Design an extension with real camera observations, tokenization and a learned fusion head; do not send actions to real hardware.

## Knowledge questions
1. What distinguishes a VLA from CLIP? 2. Why include robot state? 3. What is behavior cloning? 4. What is the action space? 5. Why normalize torque? 6. Why separate held-out samples? 7. Which components are learned? 8. Why reuse the session? 9. How do physics and policy frequencies differ? 10. Why does low held-out MSE not guarantee safe closed-loop behavior?

## References
- https://openvla.github.io/ — full-scale pretrained VLA context
- https://docs.pytorch.org/docs/stable/onnx_export.html — export
- https://mujoco.readthedocs.io/en/stable/ — simulator

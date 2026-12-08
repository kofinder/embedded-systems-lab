# Development roadmap

One application, no lesson folders. Build and verify each change before continuing.

- [ ] Verify starter compilation and native/Python headless tests on the target workstation.
- [x] Implement local Panda tabletop scene, cubes, target and camera source; verify live physics/viewer on target workstation.
- [x] Implement robot state/position command contracts and named MuJoCo adapter; live verification pending.
- [ ] Implement FK, IK, joint and Cartesian controllers.
- [ ] Implement scripted pick/place and tests for task completion.
- [ ] Add camera observation pipeline and ROS 2 adapters (interfaces, simulation, control, perception, policy, bringup).
- [ ] Collect expert demonstrations and define data/model metadata.
- [ ] Implement small VLM and VLA, train and evaluate in Python.
- [ ] Export ONNX, compare PyTorch and ONNX outputs, integrate C++ inference.
- [ ] Close the loop, benchmark latency and task success, release.

Use `make setup`, `generate`, `inspect`, `run`, `build`, `clean`, `test` as stable public commands. Later add explicit `train`, `export`, `benchmark`, `format`, and `lint` only when implemented. Avoid expensive training in build/generate. Keep all generated files project-local except installed dependencies.

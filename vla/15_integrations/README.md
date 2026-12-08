# VLA Learning Lab 15 — Integration

## WHAT / WHY / WHEN / WHERE / HOW

Inputs: red grid xy, blue grid xy, instruction ID (1 red, 2 blue), normalized starting xy, step bound and maximum decisions. Compose the same synthetic vision/language interface, target selection, bounded action and kinematic feedback. Output final xy, steps and success flag. The default system requires no VLM, ONNX or ROS; optional adapters demonstrate those boundaries separately.

This lesson isolates the named concept in the shared normalized planar-grid robotics setting. Use it before connecting a learned policy to a simulator. All actions are numerical examples, not hardware commands.

## Source reading order

1. `src/create_model.py` writes the editable fixture.
2. `src/inspect_model.py` displays the inputs.
3. `src/inference.py` implements the algorithm.
4. `src/main.cpp` independently implements the same algorithm in C++17.
5. `src/test_model.py` checks the reference and edge cases; `expected.txt` is the default reference.

## Input and output

Default input: `6 5 1 2 1 0 0 0.14285714285714285 10`

Expected output: `0.8571428571428571 0.7142857142857143 6 1`

## Run and verify

```bash
make setup
make generate
make inspect
make build
make run
make test
```

`make run MODE=python` and `make run MODE=cpp` run separately. `make test` checks the default fixture against the reference and cross-language parity.

## Experiments

- Calculate the default output by hand before running.
- Change one meaningful input in `model/integrations.txt`; predict the result, then compare Python and C++.
- Try invalid input (NaN, missing values or invalid bounds); both applications should reject it.
- Read `test_experiment` in `src/test_model.py`, reproduce its scenario and explain the expected behavior.
- Restore with `make generate` before `make test`.

## Mastery

- [ ] Explain input units and output semantics.
- [ ] Trace the algorithm and identify validation boundaries.
- [ ] Compare Python and C++ results.
- [ ] Explain what would change for a real robot.

[Workspace guide](../README.md)

## Optional integration with lesson 13

After training and exporting `13_tiny_vla/model/policy.onnx`, run this adapter with the same VLA Python environment (which must have ONNX Runtime installed):

```bash
PYTHONPATH=../common ../../.venvs/vla/bin/python src/onnx_adapter.py --instruction 'pick blue'
```

It prepares the eight-feature observation and prints raw and bounded two-dimensional proposals. It neither runs physics nor publishes actuator commands. ROS 2 and pretrained VLM adapters remain extension exercises: preserve timestamp, frame, units, observation shape, normalization, timeout and validity in the interface. Refer to ONNX Phase 18 for middleware mechanics. The default capstone does not depend on other workspaces.

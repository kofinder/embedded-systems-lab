# VLA Learning Lab 07 — Dataset

## WHAT / WHY / WHEN / WHERE / HOW

Fixture: record count then rows of episode_id, state_x, state_y, target_x, target_y. Expert labels are target minus state. Split by episode parity (even train, odd test), preventing adjacent frames of the same episode leaking across sets. Output train/test counts and mean expert dx/dy in each split.

This lesson isolates the named concept in the shared normalized planar-grid robotics setting. Use it before connecting a learned policy to a simulator. All actions are numerical examples, not hardware commands.

## Source reading order

1. `src/create_model.py` writes the editable fixture.
2. `src/inspect_model.py` displays the inputs.
3. `src/inference.py` implements the algorithm.
4. `src/main.cpp` independently implements the same algorithm in C++17.
5. `src/test_model.py` checks the reference and edge cases; `expected.txt` is the default reference.

## Input and output

Default input: `4 0 0 0 0.5 0.25 0 0.25 0 0.5 0.25 1 0 0 0.25 0.5 1 0 0.25 0.25 0.5`

Expected output: `2 2 0.375 0.25 0.25 0.375`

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
- Change one meaningful input in `model/dataset.txt`; predict the result, then compare Python and C++.
- Try invalid input (NaN, missing values or invalid bounds); both applications should reject it.
- Read `test_experiment` in `src/test_model.py`, reproduce its scenario and explain the expected behavior.
- Restore with `make generate` before `make test`.

## Mastery

- [ ] Explain input units and output semantics.
- [ ] Trace the algorithm and identify validation boundaries.
- [ ] Compare Python and C++ results.
- [ ] Explain what would change for a real robot.

[Workspace guide](../README.md)

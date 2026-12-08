# VLA Learning Lab 14 — Pretrained VLA inference

## WHAT / WHY / WHEN / WHERE / HOW

Offline synthetic replay of seven normalized action values. First six are illustrative signed continuous coordinates scaled by 0.1; seventh is a binary gripper flag from sign (zero maps to open=0). These are NOT OpenVLA normalization statistics, units, or outputs. See optional openvla_predict.py for genuine model inference with a checkpoint-specific unnormalization key. Never execute these outputs on a robot.

This lesson isolates the named concept in the shared normalized planar-grid robotics setting. Use it before connecting a learned policy to a simulator. All actions are numerical examples, not hardware commands.

## Source reading order

1. `src/create_model.py` writes the editable fixture.
2. `src/inspect_model.py` displays the inputs.
3. `src/inference.py` implements the algorithm.
4. `src/main.cpp` independently implements the same algorithm in C++17.
5. `src/test_model.py` checks the reference and edge cases; `expected.txt` is the default reference.

## Input and output

Default input: `0 -1 1 0.5 -0.5 0 1`

Expected output: `0 -0.1 0.1 0.05 -0.05 0 1`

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
- Change one meaningful input in `model/vla_inference.txt`; predict the result, then compare Python and C++.
- Try invalid input (NaN, missing values or invalid bounds); both applications should reject it.
- Read `test_experiment` in `src/test_model.py`, reproduce its scenario and explain the expected behavior.
- Restore with `make generate` before `make test`.

## Mastery

- [ ] Explain input units and output semantics.
- [ ] Trace the algorithm and identify validation boundaries.
- [ ] Compare Python and C++ results.
- [ ] Explain what would change for a real robot.

[Workspace guide](../README.md)

## Optional: actual pretrained OpenVLA inference

This is separate from the synthetic C++ decoder and is not needed for `make test`. Follow the [official model card](https://huggingface.co/openvla/openvla-7b) and [repository](https://github.com/openvla/openvla) for compatible dependencies (use a separate environment with the upstream requirements). Review the checkpoint's custom Python code before enabling it; use a pinned commit SHA, not a floating branch. Do not run with secrets accessible. CUDA BF16 and substantial memory/storage are needed. No checkpoint is bundled. Use an appropriate image and dataset-specific normalization key (the official BridgeV2 example uses `bridge_orig`).

```bash
python src/openvla_predict.py --image /path/to/image.png \
  --instruction 'pick up the red block' --unnorm-key bridge_orig \
  --revision YOUR_REVIEWED_40_CHARACTER_SHA --allow-reviewed-model-code
```

The JSON contains decoded model predictions, not validated physical commands. Do not reuse the synthetic replay's scaling with OpenVLA or assume that different embodiments share action conventions. The C++ path is an offline educational decoder, not native execution of OpenVLA. Actual model download/inference was not verified in the packaging environment.

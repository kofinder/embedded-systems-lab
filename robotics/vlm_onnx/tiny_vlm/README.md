# Tiny VLM: PyTorch to ONNX

## Goal

Understand how a trained multimodal neural network becomes a portable computation graph. The standalone source has 11,740 parameters, a 12-token vocabulary, a patch encoder, visual projector, global fusion, and causal self-attention. This integration imports that exact implementation and trained checkpoint. It does not retrain or recreate parameters.

## Graph contract

| Name | Shape | Type | Meaning |
|---|---|---|---|
| image | [1,8,8,3] | float32 | RGB HWC pixels normalized by 255 |
| question | [1] | int64 | 2=color, 3=shape, 4=position |
| prefix | [1,2] | int64 | BOS and second token |
| logits | [1,2,12] | float32 | Unnormalized vocabulary scores |

Vocabulary: `<bos>`=0, `<eos>`=1, color=2, shape=3, position=4, red=5, green=6, blue=7, square=8, cross=9, left=10, right=11.

The original model accepts a one- or two-token decoder prefix. For simpler static inference we always supply two tokens. Causal attention masks future positions, so the first decoder output is independent of the second input token. The exporter verifies the equivalence against the original model on the entire test split before writing ONNX.

1. Run the graph with prefix `[0,0]`; take logits `[0,0,:]` and argmax to get answer token `a`.
2. Run again with prefix `[0,a]`; take logits `[0,1,:]` and argmax to get the second token (expected EOS).
3. Decode both using the shared vocabulary. No softmax needed for argmax. Do not force EOS; test it.

The graph covers tensor computations; the host application performs input preparation, token selection and decoding. It uses no KV cache, has fixed batch size 1 and produces exactly two tokens. It is not a general VLM chat model.

## Files and commands

| Command | Script | Result |
|---|---|---|
| make setup | common/scripts/setup.sh | isolated environment |
| make generate | src/create_model.py | model/tiny_vlm.onnx, test.txt, reference.npz, export.json |
| make inspect | src/inspect_model.py | tensor signatures, operator counts, initializer dimensions |
| make build | src/main.cpp | build/tiny_vlm_demo |
| make run MODE=python | src/inference.py | ONNX Runtime Python inference |
| make run MODE=cpp | src/main.cpp | ONNX Runtime C++ inference |
| make test | src/test_model.py | numerical parity on every held-out row |
| make clean | common/scripts/clean.sh | remove generated integration artifacts |

`export.json` records SHA-256 hashes of checkpoint, model, test dataset and reference values and the package versions used. Tests verify generated artifact hashes before inference. `reference.npz` contains PyTorch outputs, not ONNX outputs. If checkpoint changes, regenerate; the test intentionally uses the export-time reference rather than loading the training project again.

## Experiments

- `make run MODE=all SAMPLE=0 PROMPT=color`, then `PROMPT=shape` and `PROMPT=position`. Both languages should agree. A prompt override may differ from the original row label; only the original question is used in the accuracy test.
- Inspect operator counts. Find MatMul, Softmax, Gather, Reshape and Transpose in the exported graph. The actual decomposition depends on the exporter. Open the generated model locally in Netron if installed.
- Compare `logits1` and `logits2` in both languages. `make test` checks all token pairs and all 24 logits per question, with atol=0.0002, rtol=0.0001. It also requires source answer+EOS accuracy >=90%.
- Change a training seed or epochs in the standalone lab, retrain and re-export. Compare weights, outputs and accuracy. Never overwrite the reference with ONNX outputs to make tests pass.
- For a follow-up lesson: split vision encoder and decoder into two graphs; then consider dynamic sequence lengths, KV cache, quantization and profiling.

## Troubleshooting

- Missing checkpoint: train `robotics/vlm/tiny_vlm` first (use the trained-learning revision, not the older reviewed ZIP).
- SDK not found: set `ONNXRUNTIME_ROOT` to the existing SDK containing `include/onnxruntime_cxx_api.h` and `lib/libonnxruntime.so` (or supported suffix paths).
- Unsupported IR/opset: align SDK and Python ONNX Runtime versions; use a compatible newer SDK if necessary. No automatic SDK replacement is performed.
- Package conflicts: check the integration venv and run `env -u PYTHONPATH -u PYTHONHOME ../../.venvs/vlm_onnx/bin/python -m pip check` from this lab. Setup unsets inherited Python paths.
- If a partial export fails, run `make clean` and `make generate` again.

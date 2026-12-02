# VLM + ONNX learning project

This is a separate integration project for the standalone `vlm-trained-learning.zip` Tiny VLM. It reuses the trained checkpoint and the existing ONNX Runtime SDK, not a new random model. Neither existing project is changed.

## Workspace

```text
robotics/
  .venvs/{vlm,onnx,vlm_onnx}/
  third_party/onnxruntime/    # existing C++ SDK, include/ and lib/
  vlm/tiny_vlm/              # standalone training project
  onnx/                      # existing ONNX learning labs
  vlm_onnx/
    common/                  # shared Make, CMake, scripts
    tiny_vlm/                # integration lab
```

Linux/WSL, C++17, CPU-first. The integration creates its own environment to avoid modifying either existing venv. It installs CPU PyTorch for export and ONNX/ONNX Runtime for conversion and inference. The Python runtime itself uses only NumPy and ONNX Runtime. C++ uses only the existing ONNX Runtime SDK; neither needs llama.cpp. Package downloads require internet. Override `VLM_ONNX_PYTHON` to reuse a compatible existing interpreter if desired; `make setup` installs packages into that interpreter, so choose deliberately.

## Run the full lifecycle

From `robotics/` (after extracting this ZIP alongside `vlm/` and `onnx/`):

```bash
cd vlm/tiny_vlm
make setup
make dataset
make generate
make train
make build
make test

cd ../../vlm_onnx/tiny_vlm
make setup
make generate
make inspect
make build
make run MODE=all PROMPT=color SAMPLE=0
make test
```

If you already trained the standalone model, skip the first block. `make generate` (alias `make export`) reads the trained source checkpoint and test dataset, creates the ONNX file, captures PyTorch reference logits and copies test rows. It refuses an untrained checkpoint. `make clean` removes only the integration lab outputs; it never deletes source checkpoints or shared environments. Re-export after retraining.

Overrides (absolute paths recommended):

```bash
make generate VLM_SOURCE=/path/to/vlm/tiny_vlm
make build ONNXRUNTIME_ROOT=/path/to/onnxruntime
make run MODE=cpp SAMPLE=0 PROMPT=shape
```

See [tiny_vlm/README.md](tiny_vlm/README.md) for tensor contracts and exercises, and [VALIDATION.md](VALIDATION.md) for tested and untested items.

## References

- PyTorch ONNX exporter: https://docs.pytorch.org/docs/stable/onnx.html
- ONNX Runtime Python: https://onnxruntime.ai/docs/get-started/with-python
- ONNX Runtime C++/PyTorch inference: https://onnxruntime.ai/docs/tutorials/accelerate-pytorch/pytorch.html

The fixed-shape teaching export explicitly uses the legacy exporter (`dynamo=False`) and opset 17. The modern exporter is recommended upstream for new general-purpose exports; it is a future exercise here. Check the compatibility of your installed ONNX Runtime with the exported IR and opset. This lab exports our Tiny VLM, not SmolVLM or a GGUF model.

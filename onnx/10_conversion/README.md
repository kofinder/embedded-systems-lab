<!-- Phase 10 | Folder: 10_conversion | Model: conversion.onnx -->

# Lesson 10 — ONNX Conversion

Train a PyTorch model, export it to ONNX, inspect its graph and compare PyTorch,
ONNX Runtime Python and ONNX Runtime C++ predictions. This lab uses synthetic
sensor-like features, not real robot calibration data.

## 1. WHAT, WHY, WHEN, WHERE, HOW

| Question | Answer |
|---|---|
| WHAT | Translate supported model computation and learned parameters to ONNX. |
| WHY | Run the trained computation in another runtime, without PyTorch in native deployment. |
| WHEN | After training, before deployment and optimization. |
| WHERE | Between the training framework and target runtime. |
| HOW | Train, switch to evaluation mode, export, check, inspect and compare outputs. |

Conversion does not train the model. A checkpoint contains parameter state; a
PyTorch state_dict alone does not describe the forward computation. ONNX contains
an executable graph representation plus parameters and metadata. ONNX Runtime
loads and executes compatible models; it does not need the training dataset.

## 2. Architecture

```text
robotics/
  .venvs/onnx/                    shared Python environment
  third_party/onnxruntime/        native SDK
  onnx/
    common/                      existing scripts, project.mk, project.cmake
    10_conversion/
      Makefile
      CMakeLists.txt
      requirements.txt           extra training/export dependencies
      README.md
      model/.gitkeep
      src/
        network.py                model, synthetic data, training and test cases
        create_model.py           train, export, save references
        inspect_model.py          inspect generated ONNX
        inference.py              compare PyTorch and ORT Python
        main.cpp                  compare ORT C++ against PyTorch fixtures
```

No common infrastructure changes. The shared Makefile calls the standard entry
points. The extra requirements file is picked up by shared setup.sh.

## 3. Setup and run

From `robotics/onnx/10_conversion` on Linux, optionally install CPU-only PyTorch
first, to avoid pulling a large GPU package in the shared environment:

```bash
../../.venvs/onnx/bin/python -m pip install 'torch>=2.6' --index-url https://download.pytorch.org/whl/cpu
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
```

If the shared environment already has compatible CPU PyTorch, skip the explicit
CPU installation. PyTorch in another venv (e.g. VLM) is not automatically visible
in this venv. For other platforms use the official installation instructions
(https://pytorch.org/get-started/locally/). Set `ONNX_PYTHON` or
`ONNXRUNTIME_ROOT` if your existing shared infrastructure uses alternative paths.
Do not install the Python wheel expecting it to supply the native SDK headers.

`make run` runs both programs. `make clean` deletes the generated model and
build artifacts, including the training checkpoint and test fixtures. Regenerate
before running after a clean. Do not delete `build/` between generation and tests.

## 4. Model and data

We choose a simple supervised linear regression: three features in, two out.
There is no activation, so negative output values are legal. For every sample:

```
y0 = 1.5*x0 - 2*x1 + 0.5*x2 + 0.75
y1 = -x0 + 0.25*x1 + 2*x2 - 0.5
```

These equations generate labels, not manually assigned model weights. SGD learns
parameters from 512 synthetic samples; 64 independently generated samples are
held out for evaluation. Inputs are float32. There is no physical sensor or robot
in the loop. Three fixed sets of test inputs have batch sizes 1, 2 and 8.

| Object | Shape | Meaning |
|---|---|---|
| X | [N, 3] | Input features |
| PyTorch weight | [2, 3] | Six coefficients |
| PyTorch bias | [2] | Two offsets |
| Y | [N, 2] | Predictions |

PyTorch nn.Linear stores weights in [out_features, in_features] order. The
computation is `X @ W.T + B`. Earlier manually authored ONNX lessons stored W
in [in_features, out_features] order and used `X @ W + B`. Both are equivalent
with the appropriate layout. Eight float32 parameters occupy 32 raw bytes.
Exporter rewrites can change the initializer layout or the graph node count.

```python
class CalibrationModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.linear = nn.Linear(3, 2)
    def forward(self, x):
        return self.linear(x)
```

## 5. Training

Read `src/network.py`. Predict, calculate mean squared error, differentiate with
backpropagation, and update parameters using SGD. The training loop uses 200
full-batch epochs, learning rate 0.1, fixed seeds and one CPU thread.

```python
optimizer.zero_grad()
loss = criterion(model(x), y)
loss.backward()
optimizer.step()
```

MSE is the mean of squared differences across samples and output features.
Gradients tell us how changes in parameters affect the loss; SGD subtracts a
scaled gradient. Gradients accumulate unless reset. `model.train()` enables
training behavior; `model.eval()` selects evaluation behavior. `no_grad()` and
`inference_mode()` disable gradient tracking (separately from eval mode).
This linear model has identical forward behavior in train/eval mode, but dropout
and batch normalization in other networks behave differently.

A real training run in the authoring environment (PyTorch 2.10.0+cpu) produced:

| Epoch | Training MSE before update |
|---|---:|
| 1 | 7.8126378 |
| 50 | 0.00032778463 |
| 100 | 2.3186669e-08 |
| 200 | 6.2997524e-13 |

Held-out MSE after training: 7.2606504e-13. Exact floating-point values may differ
with versions/platforms. The script requires held-out MSE < 1e-6.
This is a simple noiseless synthetic task, not evidence of real-world accuracy.

## 6. Conversion (modern exporter)

The default is the recommended torch.export-based exporter (`dynamo=True`).
The lab requests opset 18, not 13, and retains the exporter's actual IR version.
Use compatible ONNX and ONNX Runtime installations. Do not edit IR/opset numbers
just to make an unsupported model load. The example input has two rows to help
avoid specializing the batch dimension to one. `dynamic_shapes` marks dimension
0 as dynamic; dimension 1 remains 3. Actual symbolic names may differ from N.

```python
torch.onnx.export(
    model, (example,), str(staged), dynamo=True,
    input_names=['X'], output_names=['Y'], opset_version=18,
    dynamic_shapes=({0: torch.export.Dim('N', min=1)},),
    external_data=False,
)
```

This small model fits in a single file. Larger models may need external tensor
data. Dynamic shapes do not make all shapes legal; operator and export
constraints still apply. Validate each intended runtime shape.

### Optional legacy exporter

```bash
EXPORT_MODE=legacy make generate
make inspect
make run MODE=python
make run MODE=cpp
```

The legacy TorchScript-based path explicitly sets `dynamo=False`, requests
opset 13 and uses `dynamic_axes`. It is deprecated in modern PyTorch, and is
included only to connect with earlier labs; use the modern path by default.
It may be removed in a later release. Both paths overwrite the baseline model
and fixtures when generation succeeds. Save a copy outside the lab before
comparing export modes. No fixed node count or IR is assumed. Actual opset is
printed; some modern exporters may warn about opset conversion or choose a
higher opset when the requested conversion is unsupported.

## 7. Inspect the ONNX representation

`make inspect` loads the generated model, runs the checker and prints:

- Actual IR and opset imports, producer and file size.
- Input/output names, shapes and element types.
- Operator instances, tensor connectivity and attributes.
- Initializer names, dimensions, values and raw byte count.

A linear layer commonly exports as Gemm or MatMul/Add (possibly with a
Transpose). Do not assume the exact same graph structure for both exporters.
Use Netron (https://netron.app/) to visualize it and connect each field back to
Tensor, Operator, Node, Attribute, IO, Initializer, Graph and Model lessons.

## 8. Three distinct verification tasks

| Check | Meaning |
|---|---|
| Held-out MSE | Has the learned model approximated the synthetic target? |
| ONNX checker | Is the serialized ONNX model structurally valid? |
| Output parity | Does ONNX Runtime match the source PyTorch model? |

Passing one does not imply passing the others. Python loads the saved state_dict
and compares output tensors for batch sizes 1, 2, 8. It checks shapes, float32 and
allclose with absolute and relative tolerances 1e-5. C++ reads input and PyTorch
reference outputs from a plain-text fixture, checks types and shapes and uses
`abs(actual-reference) <= 1e-5 + 1e-5*abs(reference)`; non-finite results fail.

For X=[1,2,3], the target Y is [-0.25,5]. For X=[-1,0,2], it is [0.25,4.5].
For X=[0,0,0], it is [0.75,-0.5]. The learned model approximates those values.
Conversion should preserve its learned predictions, not replace them with the
analytical target. The checks run on CPU; accelerator parity is a separate task.

## 9. Artifacts and deployment

```
model/conversion.onnx                     exported deployment artifact
build/conversion_artifacts/weights.pt      PyTorch state_dict
build/conversion_artifacts/training.json   loss history, version and export mode
build/conversion_artifacts/reference.txt   PyTorch inputs and predictions
build/conversion_demo                     native executable
```

Reference format: number of cases; for each case, N, then N*3 input floats,
then N*2 expected floats in row-major order. The fixture is generated by
PyTorch, not by ONNX Runtime. CTest uses the same C++ verifier. A real deployment
needs the ONNX model and compatible runtime (plus application and any external
model data), not the checkpoint or training data. This lab's C++ verifier also
needs the fixture for its test purpose. Python uses the checkpoint only for
comparison. No PyTorch libraries are linked into the native program.

## 10. Experiments — predict, modify, verify, restore

1. Run generation; record initial/final loss and held-out MSE.
2. Calculate targets for the three sample inputs above by hand.
3. Print initial weights before training; compare with learned weights.
4. Reduce epochs to 20; observe poorer fit and the training guard. Temporarily
   relax the guard only for a deliberate experiment, not as a fix for bad training.
5. Change learning rate from 0.1 to 0.01; observe loss and fit.
6. Change the target coefficient in network.py; retrain and compare parameters.
7. Inspect the actual initializer orientation and node operators.
8. Compare model bytes and graph structure for modern and legacy export modes.
9. Remove dynamic_shapes (or dynamic_axes for legacy), regenerate, and observe
   the generator's dynamic-interface guard; if studying fixed shapes, adjust
   the guard and use only matching batches temporarily.
10. Add another test batch in Python (e.g. N=16); compare parity. To add the
    same case to C++, update the fixture generation and expected case checks.
11. Supply float64 or [2,4] to ORT; observe the interface error.
12. Modify a saved ONNX initializer in a temporary copy but keep PyTorch
    unchanged. Compare predictions to observe a parity failure.
13. Inspect `training.json` and plot log-scale MSE using your preferred tool.
14. Run `make test` after generation/build; understand what is actually tested.
15. Explain why deploying the C++ inference application does not require torch.

Restore the original source after each experiment and regenerate all fixtures.
Do not reuse stale references after modifying the model.

## 11. Robotics, VLM and VLA

For a real calibration model, replace synthetic features with synchronized,
validated sensor data, with defined units and coordinate frames, and evaluate
on independently collected conditions. For vision/language/action models,
conversion may need preprocessing, tokenization, dynamic sequence lengths,
external weights, custom operators, and separate handling of caches or action
heads. Exportability and runtime support must be tested model by model. ONNX
is a representation, not a model architecture. Do not deploy the synthetic
model to command actuators; safety/control constraints must be separately handled.

## 12. Knowledge check

Try answering before reading the solutions.

1. Does ONNX export learn weights?
2. What does a state_dict store, and what does it omit?
3. Why call model.eval()?
4. What is the PyTorch linear weight shape here?
5. Why can an ONNX graph have different nodes from the PyTorch source?
6. What is the difference between dynamic_shapes and dynamic_axes?
7. Why keep the actual exported IR version?
8. Does a low training loss prove conversion parity?
9. Why is the C++ reference generated by PyTorch?
10. Does the C++ deployment need the training framework?

Answers: (1) No. (2) Parameter/buffer state, not the forward architecture by itself.
(3) Select evaluation behavior. (4) [2,3]. (5) Export can translate, decompose
or optimize equivalent computations. (6) Modern and legacy exporter mechanisms
for specifying dynamic dimensions, respectively. (7) It reflects representation
requirements, not an arbitrary application revision. (8) No. (9) Independent
source-framework reference. (10) No, but it needs a compatible native runtime.

## 13. Mastery checklist

- [ ] Explain training, export, verification and deployment as separate stages.
- [ ] Train the source model and explain its loss.
- [ ] Explain weight orientation and dynamic batch shape.
- [ ] Inspect exported graph and actual versions.
- [ ] Compare PyTorch and ORT Python outputs.
- [ ] Compare PyTorch and ORT C++ outputs.
- [ ] Explain why output parity is not task accuracy.
- [ ] Complete experiments and compare exporter paths.

## 14. Verification and limitations

Training was executed successfully with PyTorch 2.10.0+cpu. Python syntax and
Makefile dry runs are checked during packaging. ONNX, ONNX Runtime, onnxscript
and the native SDK were unavailable in the authoring environment; actual export,
checker, ORT parity and native build must be verified locally. No generated
model or fixture is packaged: make generate creates them on your system.

References:
- https://docs.pytorch.org/docs/stable/onnx.html
- https://docs.pytorch.org/tutorials/beginner/onnx/export_simple_model_to_onnx_tutorial.html
- https://onnxruntime.ai/docs/reference/compatibility.html
- https://onnx.ai/onnx/repo-docs/IR.html

Next: Lesson 11 — Integrations (application-level preprocessing, inference,
postprocessing, and a robotics-oriented deployment pipeline).

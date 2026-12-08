<!-- Phase 11 | Folder: 11_integrations | Model: integrations.onnx -->

# Lesson 11 — ONNX Integrations

**Embedded Systems Lab / Robotics / ONNX**

Learn how to integrate a model into a complete application, using simulated three-joint robot measurements. Python and C++ read the same CSV, enforce the same application contract, use one ONNX Runtime session each, verify results against independent calculations, and report latency. No real robot, ROS 2, GPU, network download or PyTorch training is required for this lab (apart from installing the shared dependencies if missing).

> Educational diagnostics only. This model is deterministic and manually authored, not trained, not a controller and not a safety-certified monitor. Do not connect its outputs to actuators or use its limits as real robot safety limits.

## 1. WHAT — Integration

A model is only a computational component. Integration connects it to a data source, application interface, error handling, timing, and downstream consumers. The model does not know which joint a feature represents or whether the source is trustworthy unless the surrounding application enforces that contract.

## 2. WHY — Application contracts

A shape-correct tensor can contain wrong units, joint order, stale readings or invalid numerical values. A reliable application must validate inputs and outputs, reuse sessions, handle errors and measure latency. Model correctness and application correctness are separate concerns.

## 3. WHEN — Lifecycle

1. Define the input/output contract and intended task.
2. Develop or train the model; export supported operations when needed.
3. Validate its graph and compare numerical results with a reference.
4. Connect application data and preprocessing.
5. Validate outputs, benchmark and test invalid input paths.
6. Deploy and monitor under the actual hardware and system requirements.

This lab uses a manually authored model to isolate steps 4–5. Lesson 10 covered training and conversion.

## 4. WHERE — Project architecture

```text
onnx/
├── common/                # Existing shared infrastructure (unchanged)
└── 11_integrations/
    ├── Makefile
    ├── CMakeLists.txt
    ├── README.md
    ├── data/
    │   └── sensor_frames.csv
    ├── model/
    │   └── integrations.onnx   # Generated
    ├── src/
    │   ├── create_model.py
    │   ├── inspect_model.py
    │   ├── pipeline.py
    │   ├── inference.py
    │   ├── test_pipeline.py
    │   └── main.cpp
    └── build/            # Generated
        ├── integrations_demo
        └── integration_artifacts/
            ├── python_trace.csv
            └── cpp_trace.csv
```

`Makefile` includes `../common/project.mk`. CMake includes `../common/project.cmake`. No changes to those files are needed. The source fixture is deliberately outside the generated model and build directories, so the existing `make clean` preserves it.

## 5. HOW — Sensor-to-result pipeline

```mermaid
flowchart TD
    A[CSV sensor replay] --> B{Finite and within simulated range?}
    B -- No --> R[REJECTED: skip inference]
    B -- Yes --> C[Actual minus target]
    C --> D[Divide by 10 degrees]
    D --> E[FLOAT32 tensor 1 x 3]
    E --> F[Reusable ONNX Runtime session]
    F --> G[score and peak]
    G --> H[Validate shape type values and parity]
    H --> I[Diagnostic status and timing trace]
```

### Input contract

| Field | Requirement |
|---|---|
| Actual and target | Each has three finite angles in degrees, J1/J2/J3 order |
| Simulated angle range | Inclusive [-180, 180] degrees, not physical joint limits |
| Error convention | actual minus target, direct difference (no wraparound) |
| Normalization | Divide by 10 degrees |
| Tensor name | X |
| Type | FLOAT32 |
| Shape | Model [N, 3], application [1, 3] |
| Metadata | lab.contract = joint-error-v1 |

The fixture assumes non-wrapping joint coordinates. A real continuous joint might need shortest-angle distance and a robot-specific coordinate convention. A dynamic model batch dimension does not mean the application currently batches its inputs.

### Model graph

```text
 X [N,3] --> Abs --> A [N,3] --+--> MatMul(W) --> score [N,1]
                              |
                              +--> ReduceMax(axes=[1], keepdims=1) --> peak [N,1]
```

Initializer W is a FLOAT32 column vector `[0.25, 0.5, 0.25]`, shape [3,1].

- `X[j] = (actual[j] - target[j]) / 10`
- `A[j] = abs(X[j])`
- `score = 0.25*A[0] + 0.5*A[1] + 0.25*A[2]`
- `peak = max(A[0], A[1], A[2])`

The `ReduceMax` axes are an attribute in opset 13; newer versions may use an input tensor instead. The model uses IR 8, opset 13 and CPU-compatible operators. It is checked and shape-inferred at generation time. The weight vector has three stored values (12 raw bytes).

### Output contract and diagnostic policy

Both outputs are FLOAT32 [1,1] for each application frame. They must be finite, nonnegative, and satisfy score <= peak (within tolerance). The maximum possible normalized error under the simulated angle bounds is 36. The diagnostic policy is application code, not a graph operation:

| Condition | Result |
|---|---|
| Invalid sensor frame | REJECTED, inference skipped |
| Valid frame and peak < 1 | NOMINAL |
| Valid frame and peak >= 1 | WARNING |
| Runtime failure, malformed CSV or invalid model output | Application exits nonzero |

A threshold of 1 corresponds to a 10-degree error on any joint. It is an arbitrary educational threshold, not a robot safety standard. Do not infer safe operation from NOMINAL. There is no actuator output.

### Manual calculation

Actual [5,-2,4] degrees, target [0,0,0] degrees.

1. X = [0.5,-0.2,0.4].
2. A = [0.5,0.2,0.4].
3. score = 0.25*0.5 + 0.5*0.2 + 0.25*0.4 = 0.325.
4. peak = 0.5, so status is NOMINAL.

### Python

`pipeline.py` is independent of the inference engine. It loads the fixture, checks input ranges, preprocesses, computes a reference and postprocesses. `inference.py` owns the session and checks model metadata, names, types and shapes before replay. It calls `session.run(['score','peak'], {'X': x})`. `--reference-only` runs just application logic and does not pretend to execute ONNX.

### C++

`main.cpp` implements the same pipeline with native types. `Runner` owns its `Ort::Env`, session options and session. The input `std::array<float,3>` stays alive during synchronous `Run`; `Ort::Value::CreateTensor` wraps that buffer without taking ownership. Output scalars are copied before output tensors are destroyed. Runtime metadata, tensor interfaces and output values are checked. CPU is the default provider; no accelerator is configured.

The fixture format is deliberately simple, unquoted comma-separated numeric fields. Python's CSV parser supports quoting, but the C++ reader does not implement general CSV quoting. Keep the supplied format for cross-language replay. Malformed records terminate the application, while parsed nonfinite or out-of-range measurements are rejected individually.

## 6. SETUP AND RUN

Extract `onnx_integrations_project.zip` inside your existing `robotics/onnx/` directory (back up any edited `integrations/` files first).

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx
unzip ~/Downloads/onnx_integrations_project.zip
cd 11_integrations
make help
make setup
make generate
make inspect
make run MODE=python
make build
make run MODE=cpp
make test
```

`make run` executes both languages. Shared environment: `robotics/.venvs/onnx`; default C++ SDK: `robotics/third_party/onnxruntime`. Override with `ONNX_PYTHON` and `ONNXRUNTIME_ROOT` if your paths differ. The shared setup installs numpy, onnx and onnxruntime. There are no new Python dependencies.

Application-only tests (do not require ONNX or the native SDK):

```bash
../../.venvs/onnx/bin/python src/test_pipeline.py
../../.venvs/onnx/bin/python src/inference.py --reference-only
g++ -std=c++17 -DREFERENCE_ONLY src/main.cpp -o /tmp/integrations_reference
/tmp/integrations_reference model/integrations.onnx
```

The model path is used to locate the fixture even in C++ reference-only mode; the model file need not exist in that mode. Reference-only outputs are not evidence of runtime correctness.

## 7. VERIFY — Expected results

| Frame | score | peak | Status |
|---:|---:|---:|---|
| 0 | 0 | 0 | NOMINAL |
| 1 | 0.325 | 0.5 | NOMINAL |
| 2 | 0.5 | 1.5 | WARNING |
| 3 | 1 | 1 | WARNING |
| 4 | — | — | REJECTED (NaN) |
| 5 | — | — | REJECTED (190 degrees) |

Summary: `Valid=4 Rejected=2 Warnings=2`. Python and C++ compare each valid output with their independent scalar reference calculations using floating-point tolerances. Unit tests also check expected fixture values, a nonfinite target, bad output data and the maximum error boundary.

Full runtime mode writes one trace row per frame (timings blank for rejected records). Reference mode does not write runtime traces. CTest calls the normal native application, not reference mode. `make clean` deletes generated traces, binaries and the ONNX file, not the input CSV.

## 8. PERFORMANCE — What are we measuring?

Session creation and CSV reading happen outside the timed sections. The session is reused. Ten replay rounds warm up the process; fifty subsequent rounds produce 200 valid-frame measurements with the supplied fixture. Python allows `--rounds` to change this count. C++ uses 50 rounds. The displayed first-pass trace is separate from aggregate timing rounds.

- Inference: Python session.run call; C++ tensor wrapping, session.Run, and extracting/checking output tensor shape/type. These scopes are not identical; do not interpret the comparison as pure language overhead.
- Pipeline: preprocessing, inference and postprocessing/validation; excludes disk acquisition, logging and the independent reference parity check. Both are wall-clock measurements.
- Mean: arithmetic average. P50: median. P95: linearly interpolated 95th percentile. Neither is a hard maximum or deadline guarantee.

At 100 Hz the arithmetic cycle budget is 10 ms. A complete robot must also account for actual sensor acquisition, scheduling, communication, actuator/control processing and worst-case behavior. This application is not a real-time controller. A production system needs watchdogs, timestamp/freshness validation, fault management and independently enforced safety constraints. No such guarantees are implemented here.

## 9. EXPERIMENT — Practice

Back up modified files and restore after each experiment. Update the reference calculation only when intentionally changing the model contract.

| # | Practice | Expected result |
|---:|---|---|
| 1 | Run application-only tests | All four tests pass |
| 2 | Inspect original graph | Three nodes, one initializer, two outputs |
| 3 | Calculate frame 1 by hand | score 0.325, peak 0.5 |
| 4 | Change measured angles in a valid CSV row | Outputs change without generating a new model |
| 5 | Change target positions | Normalized errors and status change |
| 6 | Add NaN or inf in the target | Frame rejected before inference |
| 7 | Try 180 then 181 degrees | Boundary accepted, out-of-range rejected |
| 8 | Test error 9.9, 10, 10.1 degrees | NOMINAL, WARNING, WARNING |
| 9 | Swap feature order (values only) | Model accepts shape; weighted score may change, showing semantic mismatch |
| 10 | Change W in create_model.py; regenerate | Reference parity failure unless contract/reference updated |
| 11 | Alter metadata contract key | Startup validation fails |
| 12 | Rename an output in model and regenerate | Startup interface validation fails |
| 13 | Compare Python and C++ trace columns | Same statuses and values, timing differs |
| 14 | Change Python warmup/rounds and CPU thread settings | Timing may change; numerical parity must hold |
| 15 | Replace simulated source with a mock sensor interface | Keep validation and inference separate; no real actuation |

Optional conversion exercise: train a separate model (Lesson 10), export it and define its own new contract, outputs and independent accuracy/parity tests. Do not simply replace this model with arbitrary learned weights and expect these diagnostic meanings to hold.

## 10. How this relates to VLM / VLA

```text
Camera / text / robot state
    -> synchronization, image preprocessing, tokenization
    -> compatible vision/language/action inference components
    -> output interpretation and validation
    -> application decision or constrained planning
    -> independent safety and control systems
```

The same interface principles apply, but large VLMs/VLAs may require multiple ONNX artifacts, external tensor data, specialized operators, tokenizers, autoregressive generation, accelerator memory, and separate robotics control infrastructure. Not every model exports to ONNX without modifications. A VLA action prediction is not automatically a safe motor command.

## 11. Knowledge questions and answers

1. **What is integration?** Connecting the computation to an application contract, data source and consumers.
2. **Why preprocess?** To transform validated measurements into the exact numerical representation the model expects.
3. **Why reuse a session?** Model loading and optimization are usually setup operations, not per-frame work.
4. **Why does shape alone not guarantee valid input?** Units, order, timestamps and feature semantics also matter.
5. **Why use absolute error?** Positive and negative deviations should contribute magnitudes, not cancel one another.
6. **Why two outputs?** The weighted score summarizes error, while peak highlights the largest joint deviation.
7. **What happens to NaN measurements?** They are rejected before inference.
8. **Where is the warning threshold?** In postprocessing, outside the model.
9. **Is P95 a real-time guarantee?** No; it is a measured percentile, not a worst-case bound.
10. **Is this a trained policy?** No. It is a deterministic demonstration with manually defined parameters.

## 12. Mastery checklist

- [ ] Explain WHAT, WHY, WHEN, WHERE, HOW of model integration.
- [ ] Trace every value from raw sensor data to application output.
- [ ] Explain joint order, angle units, normalization and model metadata.
- [ ] Explain model and application responsibilities separately.
- [ ] Calculate outputs for a valid frame manually.
- [ ] Run invalid-input and output validation tests.
- [ ] Generate and inspect the model with ONNX tools.
- [ ] Verify actual Python and C++ runtime outputs.
- [ ] Compare timing traces and understand measurement limits.
- [ ] Explain why diagnostic output is not a safe robot action.

## References

- [ONNX ReduceMax operator (including version 13)](https://onnx.ai/onnx/operators/onnx__ReduceMax.html)
- [ONNX MatMul operator](https://onnx.ai/onnx/operators/onnx__MatMul.html)
- [ONNX Runtime Python API](https://onnxruntime.ai/docs/api/python/api_summary.html)
- [ONNX Runtime C++ API](https://onnxruntime.ai/docs/api/c/)

## Verification at delivery

Python syntax, four application unit tests, C++17 reference-only compilation, and Python/C++ reference replay parity were checked. Shared Makefile command routing was checked using the existing workspace archive. Actual ONNX generation, runtime inference, CTest and full native SDK compilation must still be verified on your machine because ONNX/ORT libraries and native headers are not installed in the authoring environment. No runtime timings are supplied as measured results.

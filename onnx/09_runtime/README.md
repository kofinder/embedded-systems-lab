<!-- Phase 09 | Folder: 09_runtime | Model: runtime.onnx -->

# Lesson 09 — ONNX Runtime

> Embedded Systems Lab / Robotics / ONNX. Prerequisites: Lessons 01–08.

## Learning objectives

Understand WHAT, WHY, WHEN, WHERE and HOW of ONNX Runtime (ORT), then measure, profile and verify execution in Python and C++17. This is a CPU-only baseline; no accelerator or training is required.

## 1. WHAT — Model versus runtime

ONNX is a representation of computation. ONNX Runtime is an engine that loads a compatible model, prepares execution and evaluates its outputs. An Execution Provider (EP) supplies execution capabilities for a target backend. The graph may be partitioned into supported portions; provider availability does not prove that every node runs on it.

```text
Application → input tensor → Session.Run → output tensor → application
                                  |
                        optimized graph + kernels
                                  |
                          execution provider
                                  |
                               hardware
```

## 2. WHY — Separate the model from execution

A model describes mathematical semantics; the runtime chooses implementations, manages memory and schedules operations. Separating them enables deploying a compatible artifact to different hardware without rewriting its mathematical description. Compatibility still depends on supported IR, opsets, operator kernels, data types and hardware. Optimization should preserve semantics within expected numerical tolerances.

## 3. WHEN — Runtime lifecycle

| Stage | Responsibility |
|---|---|
| Initialization | Create runtime environment and configure options |
| Session creation | Load model, optimize, assign operations, initialize resources |
| Input preparation | Allocate and populate correctly shaped and typed buffers |
| First execution | Measure initial execution for a particular shape |
| Warm-up | Repeat execution before collecting steady-state measurements |
| Inference | Reuse the session and supply new data |
| Profiling | Collect trace events in a separate session |
| Shutdown | Release session, tensors and environment |

Create a session once per model/configuration and normally reuse it across many sensor frames. Session creation is not the same cost as inference.

## 4. WHERE — Hardware and execution providers

| Example provider | Typical hardware |
|---|---|
| CPUExecutionProvider | CPU |
| CUDAExecutionProvider | Compatible NVIDIA GPU |
| TensorRTExecutionProvider | Compatible NVIDIA GPU and TensorRT |
| OpenVINOExecutionProvider | Supported Intel hardware |
| QNNExecutionProvider | Supported Qualcomm hardware |

Availability depends on the installed runtime build, dependencies and device. This lab explicitly selects CPU in Python; C++ uses the default CPU provider with no accelerator appended. Do not install GPU packages just to run this lesson.

Python: `ort.get_available_providers()` lists available providers; `session.get_providers()` lists registered providers for the session. Neither alone identifies which provider executed a particular node. Inspect the profile for provider assignment where recorded.

## 5. HOW — Session configuration

```python
import onnxruntime as ort
options = ort.SessionOptions()
options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
options.intra_op_num_threads = 1
options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
session = ort.InferenceSession('model/runtime.onnx', sess_options=options,
                               providers=['CPUExecutionProvider'])
```

C++ equivalent (inside a function with an existing model path):

```cpp
Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "RuntimeLab");
Ort::SessionOptions options;
options.SetGraphOptimizationLevel(ORT_ENABLE_ALL);
options.SetIntraOpNumThreads(1);
options.SetExecutionMode(ORT_SEQUENTIAL);
Ort::Session session(env, "model/runtime.onnx", options);
```

Keep the C++ Env alive for the session lifetime. The application-owned buffers backing an Ort::Value must stay allocated and must not be resized while the runtime uses them. Output pointers owned by returned Ort::Values become invalid when those values are destroyed.

### Graph optimization

| Level | Intent |
|---|---|
| ORT_DISABLE_ALL | Disable optional graph optimizations |
| ORT_ENABLE_BASIC | Basic graph rewrites, including constant folding and redundant-node elimination |
| ORT_ENABLE_EXTENDED | Basic plus additional fusions |
| ORT_ENABLE_ALL | Enable all supported optimization levels, including layout optimizations |

The exact optimized graph depends on the installed ORT and target provider. A saved optimized graph can include runtime-specific fused operators; do not assume it is portable or use it in place of the original model. `make inspect` prints saved graphs without requiring them to pass the general ONNX checker.

### CPU threading

Intra-op threads cooperate within an operation. Inter-op threads can schedule independent operations in parallel when parallel execution mode is enabled. This lab uses sequential execution and varies intra-op threads only. More threads do not always improve latency; synchronization, contention, memory bandwidth and scheduling can dominate small workloads. In robotics, reserve CPU resources for control, communication and sensor processing.

### Memory

The CPU memory arena may reuse allocations; memory-pattern optimization may reuse allocation plans for compatible shapes. A dynamic batch may require different plans. Neither option guarantees a fixed amount of memory. `Ort::Value::CreateTensor` can wrap a caller-owned contiguous buffer. I/O Binding allows a caller to bind existing input/output memory; the example uses preallocated CPU output memory. On accelerators, device placement and transfers matter; the CPU example does not demonstrate GPU zero-copy or eliminate all internal allocations.

## 6. Lab model — controlled optimization experiment

The graph retains the previous lesson's arithmetic but deliberately adds redundant work:

```text
X [N,3] → Identity → I → MatMul(W) → Z → Add(B) → A → Relu → Y [N,2]
                                            ↑
                      B0 [2] + B1 [2] → B ───┘
```

- W = [[1,-1],[2,0],[-1,2]]; B0 = B1 = [0.25,-0.25].
- B = [0.5,-0.5], computed entirely from constants.
- 5 original nodes, 3 initializers, 10 FLOAT32 stored elements (40 raw bytes).
- Dynamic batch N; FLOAT32 input/output; IR 8; opset 13.
- Identity is removable; the constant-only Add is foldable. Whether particular rewrites occur is observed, not asserted.
- Y = max(0, XW + B). For X = [[1,2,3]], Y = [[2.5,4.5]].
- These manually chosen parameters are not a trained model.

## 7. Project structure and setup

```text
onnx/
├── common/                   # existing shared infrastructure
└── 09_runtime/
    ├── Makefile
    ├── CMakeLists.txt
    ├── README.md
    ├── model/.gitkeep
    └── src/
        ├── create_model.py
        ├── inspect_model.py
        ├── inference.py
        └── main.cpp
```

Extract the ZIP from the `robotics/onnx/` directory, backing up any modified runtime scaffold first. Existing `common/`, `robotics/.venvs/onnx/` and `robotics/third_party/onnxruntime/` are required. Set `ONNX_PYTHON` or `ONNXRUNTIME_ROOT` when your paths differ. No new shared dependencies.

```bash
cd ~/workspaces/embedded-systems-lab/robotics/onnx/09_runtime
make help
make setup       # optional if existing dependencies installed
make generate
make inspect
make run MODE=python
make inspect     # now also shows optimized graphs
make build
make run MODE=cpp
make test
```

`make run` runs both languages. `make clean` removes the generated baseline and build directory, including reports, optimized graphs and traces. Copy artifacts you want to retain before cleaning.

## 8. Benchmark methodology

Both programs use the same input generation, mathematical reference, and configurations:

| Configuration | Optimization | Intra-op threads |
|---|---|---:|
| disabled_t1 | Disabled | 1 |
| basic_t1 | Basic | 1 |
| all_t1 | All | 1 |
| all_t2 | All | 2 |

Each uses batches N=1 and 256, 20 warm-up calls and 200 measured calls, comparing ordinary Run and preallocated I/O Binding. Correctness is checked before/after timed loops, outside the measured region. Input creation and binding setup are excluded. The timings include the invocation API overhead and runtime work; ordinary Run also returns allocated output values. Python and C++ measurements have different wrapper overheads. Python session setup includes writing an optimized model file, C++ session setup does not; compare startup only within the same workflow.

| Metric | Meaning |
|---|---|
| Session creation ms | Time spent constructing the session (Python includes optimized graph save) |
| First shape ms | First Run for this batch shape in this session (not always a cold process) |
| Mean ms | Average latency per measured invocation |
| p50 ms | Median invocation latency |
| p95 ms | 95th percentile; 95% of samples are at or below it approximately |
| Samples/s | Batch size × 1000 / mean invocation time in ms |

Samples/s estimates serial invocation throughput, not concurrent system capacity. Timings vary with load, CPU frequency, temperature, OS scheduling and runtime version. A small network mostly reveals overhead. No speedup is guaranteed. Use an optimized C++ build if comparing native application performance. Report hardware, versions, build type and thread settings. Repeat measurements; avoid comparing a profiled run with an unprofiled run.

Example arithmetic (illustrative, not measured): a batch of 256 taking 0.5 ms on average corresponds to 512,000 samples/s. This does not mean single-sample latency is 0.5/256 ms.

## 9. Profiling and generated artifacts

After `make run MODE=python`:

```text
build/runtime_artifacts/
├── optimized_disabled_t1.onnx
├── optimized_basic_t1.onnx
├── optimized_all_t1.onnx
├── optimized_all_t2.onnx
├── benchmark_python.json
└── python_profile_<timestamp>.json
```

C++ adds `cpp_profile_<timestamp>.json`. It prints timing results to stdout; capture them with `make run MODE=cpp | tee /tmp/runtime_cpp.txt` (use `set -o pipefail` in Bash to preserve failure status). Python benchmark JSON includes the ORT version, CPU count and results. Profile JSON is a trace event list; node events may include duration in microseconds and provider information. Use Perfetto (https://ui.perfetto.dev/) locally or inspect JSON directly. Do not sum all event durations as if they were non-overlapping end-to-end latency. Profile collection adds overhead, so the lab uses a separate session.

## 10. EXPERIMENT — practical exercises

Record your hypothesis, measurement and explanation for each experiment. Restore the baseline after changing code.

1. `make generate` then `make inspect`: identify the five original nodes and explain why Identity and the constant-only Add are candidates for removal.
2. Run Python and inspect again: compare original and optimized node lists. Is Identity absent? Is the constant Add folded? Are custom-domain nodes present?
3. Compare disabled/basic/all with one thread. Record p50, p95 and output equality. Fewer nodes do not necessarily imply lower latency.
4. Compare all_t1/all_t2. Explain scheduling overhead and why small workloads may not benefit.
5. Compare batch 1 versus 256. Calculate samples/s manually and explain batch latency versus throughput.
6. Change warm-up to 0, then 100 in `benchmark` and `main.cpp`. Repeat the measurements and compare variability.
7. Compare ordinary Run and preallocated I/O Binding; both must preserve the same results. The lab excludes binding setup, so include setup in a separate experiment if bindings cannot be reused.
8. Change `enable_mem_pattern` and `enable_cpu_mem_arena` (C++ DisableMemPattern/DisableCpuMemArena). Compare latency, optionally use `/usr/bin/time -v make run MODE=cpp` to measure process peak RSS (includes other allocations; not tensor memory alone).
9. Inspect the trace: find node events, durations and provider fields. Explain why profile durations differ from benchmark latency.
10. Measure session creation repeatedly versus session reuse; do not recreate sessions in your production loop without reason.
11. Change input values and confirm outputs match the independent reference. Do not regenerate for a changed batch size.
12. For an intentional negative test, change input dtype to FLOAT64 or feature count to 4. Confirm inference fails and restore the original code.
13. Compare Python/C++ results. Explain language API overhead and why this is not a universal language speed comparison.
14. If an accelerator is installed, design a separate experiment with an appropriate provider, synchronized device execution and device-resident buffers. Do not claim acceleration merely from provider registration.
15. Compute a robotics timing budget (see below) and decide whether the measured p95 leaves room for other tasks.

## 11. Robotics timing budget

For a hypothetical 100 Hz loop, the period is 10 ms. Suppose acquisition takes 1 ms, preprocessing 2 ms, inference 3 ms and postprocessing/control 1 ms. Then 3 ms remains. These are illustrative numbers; use actual end-to-end measurements. p95 is not a worst-case guarantee; CPU scheduling, interrupts, thermal throttling and contention may produce deadline misses. ORT by itself is not a hard real-time controller. Keep safety checks, actuator limits and deterministic control outside the learned policy as appropriate.

## 12. VERIFY — knowledge check

1. What is the difference between ONNX and ORT?
2. What happens during session creation?
3. Why reuse a session?
4. What is an execution provider? Does listing it prove all nodes use it?
5. What is constant folding?
6. What is intra-op versus inter-op threading?
7. Why measure first execution separately from warm runs?
8. What does I/O Binding do, and who owns the buffers here?
9. If 64 samples take 2 ms, what is estimated serial throughput?
10. Why isn't p95 a guarantee of real-time safety?

Answers: (1) Representation versus execution engine. (2) Load and prepare the graph, including applicable optimization and kernel setup. (3) Amortize preparation cost. (4) Backend for supported computation; registration is not proof of assignment. (5) Precompute constant-only operations. (6) Within-operation versus between-operation parallelism. (7) First runs can incur initial overhead. (8) Bind input/output memory; this lab's application owns the buffers. (9) 32,000 samples/s. (10) A percentile leaves a tail of slower observations and says nothing definitive about future worst-case latency.

## 13. Mastery checklist

- [ ] Explain the runtime lifecycle and session lifetime.
- [ ] Identify available providers and understand assignment.
- [ ] Compare optimization levels and inspect saved graphs.
- [ ] Understand intra/inter-op threads and memory options.
- [ ] Verify ordinary Run and I/O Binding against independent reference math.
- [ ] Measure mean, p50, p95 and throughput with a documented methodology.
- [ ] Inspect profile traces and explain overhead.
- [ ] Complete Python and C++ inference on your machine.
- [ ] Explain deployment implications for embedded robotics.

## 14. Official references

- https://onnxruntime.ai/docs/api/python/api_summary.html
- https://onnxruntime.ai/docs/api/c/struct_ort_1_1_session.html
- https://onnxruntime.ai/docs/performance/model-optimizations/graph-optimizations.html
- https://onnxruntime.ai/docs/performance/tune-performance/threading.html
- https://onnxruntime.ai/docs/performance/tune-performance/iobinding.html
- https://onnxruntime.ai/docs/performance/tune-performance/profiling-tools.html

## 15. Verification limitations

Python syntax and the separate NumPy/C++17 reference-only computations were tested during packaging. Actual model generation, runtime inference, saved optimizations, profiling and native SDK compilation require installed ONNX/ORT libraries. No latency measurements are fabricated. The lesson uses IR 8/opset 13 to match the earlier labs. Next lesson: Conversion (export a trained model from a framework, validate and compare results).

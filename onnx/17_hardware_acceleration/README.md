<!-- Phase 17 | Folder: 17_hardware_acceleration | Model: hardware_acceleration.onnx -->

# Phase 17 — ONNX Hardware Acceleration

## WHAT / WHY / WHEN / WHERE / HOW
An execution provider (EP) assigns supported graph computations to hardware-specific kernels. Use accelerators when measured latency, throughput or power requirements justify them. CPU remains useful for application logic and small workloads. ONNX Runtime supports multiple providers depending on build, drivers and device. Provider availability is not proof of node execution: inspect the profiling trace.

## Architecture
`X [N,512] -> MatMul(W [512,512]) -> Relu -> Y [N,512]`. FP32, IR 8, opset 13, dynamic batch. 262144 deterministic weights (1 MiB raw). No pretrained download or training. The weights and inputs are binary fractions so the independent reference is easy to reproduce. This is a synthetic compute benchmark, not an accuracy benchmark for a real task. One matrix multiply costs about 524288 floating-point operations per sample (multiply/add counted separately).

## Setup and run
Extract `17_hardware_acceleration/` into the existing `robotics/onnx/` directory; back up any existing edits. Keep `common/` unchanged. The existing environment and native SDK are reused.

```sh
cd ~/workspaces/embedded-systems-lab/robotics/onnx/17_hardware_acceleration
make setup
make generate
make inspect
make build
make run
make test
```

The default CPU run needs no GPU. Python also supports CUDA, TensorRT and OpenVINO if installed and registered with the runtime. C++ supports CPU and CUDA via the native SDK. Linux native paths are assumed, as in the shared workspace. Use the same runtime release and compatible provider dependencies for native and Python comparisons.

### Optional NVIDIA CUDA setup
Check `nvidia-smi` and the official CUDA EP requirements (link below). Select the matching GPU runtime package, CUDA and cuDNN major versions for your OS/architecture. Do not install CPU and GPU Python wheels together in the same environment. Prefer a separate GPU venv to avoid changing the previous labs. Example for a supported Linux x86-64 CUDA distribution, after confirming compatibility:

```sh
python3 -m venv ../../.venvs/onnx-gpu
../../.venvs/onnx-gpu/bin/python -m pip install numpy onnx onnxruntime-gpu
make inspect ONNX_PYTHON="$PWD/../../.venvs/onnx-gpu/bin/python"
ACCEL_EP=cuda make run MODE=python ONNX_PYTHON="$PWD/../../.venvs/onnx-gpu/bin/python"
```

Install matching CUDA/cuDNN libraries using the official instructions; a GPU wheel alone is not sufficient. Native C++ requires a GPU-enabled ONNX Runtime SDK (headers, shared libraries, provider libraries and dependencies); Python wheel installation does not install that SDK. Use a clean CMake build directory when switching SDKs (remove only build/ if you want to preserve generated model).

```sh
make build ONNXRUNTIME_ROOT=/absolute/path/to/gpu-sdk
ACCEL_EP=cuda make run MODE=cpp
```

Set `ACCEL_DEVICE=0` or another valid device index. Python CUDA disables TF32 when supported; C++ CUDA uses native default provider options, so exact timing comparison is not controlled for TF32. TensorRT and OpenVINO require their own compatible runtimes and configuration; Python examples: `ACCEL_EP=tensorrt make run MODE=python` and `ACCEL_EP=openvino make run MODE=python` in the appropriate environment. TensorRT requires CUDA as secondary provider. OpenVINO device selection is left to runtime defaults. No NPU, TensorRT or OpenVINO native implementation is included.

## Provider priority and fallback
Python uses explicit provider order: CPU only, CUDA then CPU, TensorRT then CUDA then CPU, or OpenVINO then CPU. An unavailable requested EP raises an error; Python verifies the first registered provider and disables automatic run-time provider retry. CPU node assignment can still occur. C++ explicitly appends CUDA and lets initialization errors propagate. Use profile events to verify actual placement, not just registered providers. The Python lab requires at least one node event tagged with the requested provider. A trace without such events is inconclusive, not proof of acceleration. Native verification is manual with the profile parser below.

## Benchmark methodology
Batches 1, 32, 128; 10 warm-ups, 50 measured calls; one CPU intra-op thread, all graph optimizations. Session creation timed separately. Host run includes output retrieval and transfers when applicable. Python CUDA additionally uses preallocated device input/output OrtValues and I/O Binding; transfers into device memory and the verification copy back are outside the timed loop. Output synchronization is included. These are different measurement scopes, not directly comparable end-to-end application times. Profile runs are separate so trace collection does not contaminate timings. CPU and GPU outputs checked independently against the reference with atol=rtol=1e-4. C++ host run also includes API overhead. No fabricated hardware numbers.

## Artifacts and verification
`build/acceleration_artifacts/python_<mode>.json`, `cpp_<mode>.csv`, and timestamped profile JSON traces. Inspect node provider events:

```sh
../../.venvs/onnx/bin/python src/profile_report.py build/acceleration_artifacts/*profile*.json
../../.venvs/onnx/bin/python src/test_reference.py
g++ -std=c++17 -O2 -DREFERENCE_ONLY src/main.cpp -o /tmp/accel_ref
/tmp/accel_ref
```

Reference checksums (sum of all outputs): batch 1 = 22.02880859375; batch 32 = 732.7060546875; batch 128 = 2930.46044921875. The native reference executable prints rounded checksums. Profiling counts are execution events, not counts of unique nodes. A GPU may be slower for small workloads. Speedup = CPU latency / GPU latency; samples per second = batch size / mean seconds per run. Measure power independently on the target hardware.

## Experiments
1. Inspect model shapes, weights and raw storage.
2. Run reference tests and compare checksums.
3. Enumerate available providers in Python and C++.
4. Run CPU baseline and record session creation.
5. Compare batch 1 and 128 throughput.
6. Change CPU intra-op threads and rerun.
7. Request CUDA on CPU-only runtime; expect explicit error.
8. Install a compatible GPU runtime separately.
9. Run CUDA host inference and inspect numerical parity.
10. Inspect profile provider events and CPU fallback.
11. Compare host runs against device-bound runs.
12. Include transfer times in a separate end-to-end measurement.
13. Compare warm-up counts and first-run latency.
14. Explore TensorRT or OpenVINO on supported hardware.
15. Design a benchmark for a previous vision model; include preprocessing and postprocessing, accuracy and power.

## Knowledge questions
1. What is an EP? 2. Why can a GPU be slower? 3. What is graph partitioning? 4. What is fallback? 5. How do you verify node placement? 6. Why reuse sessions? 7. Why warm up? 8. What is I/O Binding? 9. Why synchronize device execution? 10. Why distinguish latency from throughput?

## Verification status
Python syntax, four reference unit tests, standalone C++17 reference compilation and matching rounded checksums verified in packaging environment. Actual ONNX model generation, CPU/GPU runtime inference and native SDK compilation not verified because ONNX/ORT/native SDK and accelerators are unavailable. Generated model not bundled.

## Official references
- https://onnxruntime.ai/docs/execution-providers/
- https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html
- https://onnxruntime.ai/docs/execution-providers/TensorRT-ExecutionProvider.html
- https://onnxruntime.ai/docs/execution-providers/OpenVINO-ExecutionProvider.html
- https://onnxruntime.ai/docs/performance/tune-performance/iobinding.html
- https://onnxruntime.ai/docs/api/python/api_summary.html

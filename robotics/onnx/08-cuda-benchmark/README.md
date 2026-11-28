# Project 08 — GPU acceleration and benchmarking

## CPU baseline
```bash
./run.sh
```
Expected latency metrics and `PASS: CPU only`. Five warmups and thirty timed runs, FP32 256×512 by 512×512. Measures synchronous end-to-end Run with host tensors (GPU includes transfers), not just CUDA kernel time. No fixed speedup is promised.

## CUDA (optional, NVIDIA hardware required)
Check `nvidia-smi`. Do not replace your CPU ORT folder. Follow https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html for driver, CUDA and cuDNN compatibility. Use native runtime/EP libraries with matching API and ABI; Python GPU wheels alone are not a native C++ installation.

For a modern CUDA plugin distribution, get the compatible native plugin and its required NVIDIA libraries, then use:
```bash
./run_cuda.sh cuda-plugin /absolute/path/to/libonnxruntime_providers_cuda.so
```
This uses RegisterExecutionProviderLibrary, GetEpDevices and AppendExecutionProvider_V2. For an older/legacy native GPU build with bundled CUDA EP (API-compatible with this source), extract it to a distinct folder and use:
```bash
export ONNXRUNTIME_GPU_ROOT="$ROBOT_WS/third_party/onnxruntime-gpu"
./run_cuda.sh cuda-legacy
```
If reconfiguring a different runtime root, delete only `build-cuda` or run `cmake --fresh` before building to avoid cached paths. Set library search paths for CUDA/cuDNN according to the official instructions. CUDA mode disables CPU fallback and compares output with a CPU reference; a missing device/library fails rather than pretending GPU ran. See https://onnxruntime.ai/docs/execution-providers/plugin-ep-libraries/usage.html and https://github.com/microsoft/onnxruntime/blob/main/docs/cuda_plugin_ep/QUICK_START.md. GPU installation is hardware/version specific and not automated here.

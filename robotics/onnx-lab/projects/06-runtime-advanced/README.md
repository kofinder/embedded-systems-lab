# Project 06 — Advanced ONNX Runtime API

## Run
```bash
./run.sh
```
Expected first output per iteration: 2, 4, 6. A JSON profile named `ort_profile_*.json` is generated in this folder. Open it in https://ui.perfetto.dev/ (local file) or inspect with Python. CPU I/O binding reuses caller-owned buffers; this is not a claim of GPU zero-copy. Name allocations remain alive while bindings use them. Keep the session alive until bindings and tensors are destroyed.

Exercise: compare preallocated vs normal Run calls; use profiling to inspect node execution and experiment with thread counts.

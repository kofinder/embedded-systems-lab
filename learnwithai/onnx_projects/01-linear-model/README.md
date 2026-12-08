# Project 01 — Computational graphs and inference

## Objective
Create `y = 2x + 3` with ONNX Mul and Add nodes, validate it, run both Python and native C++.

## Run (from this folder)
```bash
./run.sh
./build/onnx_linear models/linear.onnx 10
```
Expected: default input 5 -> 13; input 10 -> 23. The script also checks five Python inputs.

## Manual steps (equivalent to the run script)
```bash
source ../env.sh
"$ONNX_PYTHON" python/create_model.py
"$ONNX_PYTHON" python/inference.py
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DONNXRUNTIME_ROOT="$ONNXRUNTIME_ROOT"
cmake --build build --parallel "$(nproc)"
./build/onnx_linear models/linear.onnx 5
```
Open this folder in VS Code using `code .`. With the Microsoft C/C++ extension installed, the included launch configuration starts GDB on the executable after you have run the build.

## Explore
`python/create_model.py` defines tensors, initializers and nodes; `src/main.cpp` uses `include/lab.hpp` for session, tensor and output lifetimes. Set a breakpoint on `model.run` or in the header with `gdb --args ./build/onnx_linear models/linear.onnx 5`. Use `break main`, `run`, `next`, `step`, `print data[0]` after initialization. Use `ldd build/onnx_linear | grep onnxruntime` to check native linking.

Optional: `"$ONNX_PYTHON" -m netron models/linear.onnx` (after sourcing ../env.sh, if Netron installed) or open in https://netron.app/.

Exercise: change weight and bias and update the expected checks in both languages. A file with weights is a model, not necessarily a trained model.

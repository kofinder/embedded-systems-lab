# Project 03 — ONNX operators and model inspection

## Run
```bash
./run.sh
```
Expect `MatMul + Add + Relu: 6, 0` and `PASS`. Matrix multiplication: [2,1] @ [[1,-2],[3,1]] = [5,-3], add [1,-1], then ReLU. Python prints ONNX IR, opset, initializer values and inferred intermediate shapes. Native C++ inspects runtime I/O metadata and checks output.

Exercise: replace ReLU with Sigmoid and calculate expected outputs; inspect in Netron. Read the operator specifications at https://onnx.ai/onnx/operators/.

# Project 04 — Neural networks from scratch

## Run
```bash
./run.sh
```
Expected predictions classify 00 -> 0, 01 -> 1, 10 -> 1, 11 -> 0. Exact probabilities vary by C++ standard library. C++ implements a 2-4-1 MLP, tanh, sigmoid, binary cross entropy derivative and stochastic gradient descent without ML libraries. Python serializes trained weights to ONNX and verifies the classes. To run only pure C++: `cmake -S . -B build && cmake --build build && ./build/xor_train`.

Exercise: reduce hidden neurons or epochs and observe convergence. The backward pass uses the old output weight before updating it. Weight matrix orientation is transposed on export to match ONNX MatMul.

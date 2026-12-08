# 02 — Shared project architecture

Use the same responsibilities for `onnx/`, `vlm/` and `vla/`, without forcing every model to use the same inputs or runtime.

| Path | Responsibility |
|---|---|
| `src/` | Python and C++ implementation, training, inference, verification |
| `model/` | Generated checkpoints and native weights |
| `dataset/` | Generated demonstrations |
| `docs/` | Concepts and exercises |
| `../common/` | Shared scripts, Make/CMake definitions and native headers |
| `Makefile`, `CMakeLists.txt` | Thin lab-local entry points |

## Data flow

```
image + instruction + state
           |
   observation builder  (Python/C++)
           | float32[8]
      feature fusion
           | float32[4]
      trained head
           | float32[2]
   validation and bounds
           |
      simulator update
           |
      next observation
```

## Backend separation

- Python: generate examples and train with PyTorch; reference NumPy inference uses exported CSV parameters.
- C++: implement the same observation contract, fusion and affine inference without Python.
- ONNX: optional export of fusion + head; Python ONNX Runtime parity check.
- Later: C++ ONNX Runtime backend with the same observation/action contract. Then choose a real VLM/VLA processor and policy; verify their own contract and model support.

The future system may use a VLM upstream for perception or semantic planning, or a VLA with its own vision-language backbone. A separate VLM is not required by every VLA. Do not blindly feed arbitrary VLM embeddings into a VLA; the interface must be trained or otherwise compatible.

A ROS 2 adapter belongs outside model inference. Connect camera/state inputs and a validated controller interface only after simulator testing. This repository has no ROS 2 dependency and never sends robot commands.

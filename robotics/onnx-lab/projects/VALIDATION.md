# Packaging validation

## Checks actually executed in the packaging environment

- All 31 Python files parsed using Python AST (syntax only).
- All 17 shell scripts passed `bash -n`.
- Both XML files parsed successfully (well-formedness only).
- All 13 project folders have a README and an executable `run.sh`.
- Project 04 pure C++ XOR network built using CMake and GNU C++ 14.2.0 and ran successfully. Predictions: 0.000104911, 0.99876, 0.999139, 0.00124901. All four classes correct. The training code wrote its 17 parameters.
- Project 05 training loop (not export) executed with locally installed PyTorch 2.10.0+cpu: prediction for x=5 was 12.999998.
- Project 09 Q-learning training loop executed with NumPy: the greedy action was right at all six nonterminal states, yielding the expected six-step trajectory. ONNX export was not executed.
- Project 10 controller gains checked using a simple Euler approximation of the stated slider dynamics, not MuJoCo; final position ~0.000282 and velocity ~0.000334 after five simulated seconds.
- Project 01 VS Code launch JSON parsed; ZIP integrity and project contents checked after packaging.

## Not executed here

This environment lacks the ONNX Python package and the target native ONNX Runtime 1.32.0 headers, as well as native OpenCV development headers, MuJoCo, Isaac Lab, ROS 2, an NVIDIA CUDA device and STM32 hardware/toolchain. Therefore ONNX model generation/checking, ONNX inference, C++ compilation against ORT, PyTorch export, real object detection, CUDA execution, MuJoCo simulation, Isaac Lab export, ROS 2 messaging, and MCU firmware build/flash/communication were not end-to-end tested here. A package installation attempt was unsuccessful. The included runtime assertions are intended to check those paths on your installation. CPU and synthetic defaults are clearly distinguished from real model/hardware operation.

Do not treat a passed syntax check or an expected output in a README as a hardware or deployment validation. Start with `01-linear-model/run.sh` on your Ubuntu machine. All projects are original educational examples, not production robot-control software.

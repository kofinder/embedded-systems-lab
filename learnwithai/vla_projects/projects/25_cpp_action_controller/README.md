# Project 25 — Native C++17 action validator and executor

**Goal:** Compile a bounded C++ action executor that interprets typed MOVE, GRIP and STOP instructions from stdin. No physical motors.

**Language:** C++17 (g++).
**Hardware:** Laptop CPU; no robot required.

## How to run (from the extracted course root)

```bash
./run.sh 25
```

Or run from this project directory:

```bash
./run.sh
```



## Expected behavior

C++ controller compiles, executes safe sample actions.

Files created at runtime go into `outputs/` at the course root.

## Inspect the implementation

Read `main.cpp` and the matching functions under `vla_course/`.
The examples are designed for step-by-step debugging in VS Code.

## Exercise

Add a maximum joint velocity over time, not just per-command position step.

## Important limitation

This course teaches components of a VLA robot stack using **synthetic imagery, constrained language and educational control policies**.
Unless explicitly stated otherwise, this project does not use a pretrained vision-language-action foundation model.
Do not connect generated commands directly to physical actuators without independent hardware safety systems.

### Optional CMake build

```bash
cd projects/25_cpp_action_controller
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
./build/vla_cpp_action_controller < actions.txt
```

To test a rejected command:

```bash
printf 'MOVE 999 0\n' | ./build/vla_cpp_action_controller
# Expected nonzero exit; command is rejected.
```

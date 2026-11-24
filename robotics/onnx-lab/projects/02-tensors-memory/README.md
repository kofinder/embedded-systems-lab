# Project 02 — Tensors and memory management

## Run
```bash
./run.sh
```
Expect `11 22 33 14 25 36`, 24 bytes of FP32 input, 24 bytes of INT64 data, and `PASS`. Addresses vary per run.

## Learn
Row-major offset = row * columns + column. Rank and dimension sizes are different. A symbolic batch dimension is reported as -1; provide a concrete positive value when allocating. `CreateTensor` with a caller-owned buffer borrows memory; do not resize/free it until inference finishes. The allocator overload owns storage. Output pointers become invalid when their owning Ort::Value is destroyed. Our helper returns a copy. FP16 is a 16-bit floating format, not an integer; use the runtime's Float16_t API if extending to that type. This project implements FP32 and INT64.

Exercise: create a third batch row and verify shape, add a check for invalid buffer size, and inspect addresses with GDB.

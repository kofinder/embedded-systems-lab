# Validation — shared architecture migration

Tested on Linux with GNU C++ 14.2, CMake, GNU Make and Python 3.13.5. The observation and action labs used the fresh shared `.venvs/vla` created by `make setup` with no third-party packages. Tiny VLA used an existing compatible environment through `VLA_PYTHON` (PyTorch 2.10.0+cpu and NumPy 2.3.5); a fresh PyTorch installation was not tested.

- Observation: setup, fixture generation, inspection, build, both run modes, CTest, reference parity, four unit tests. Edited fixture and invalid command rejection verified in both languages.
- Action: generation, inspection, C++ build, run, CTest and reference parity.
- Tiny VLA: dataset creation (1024 train, 256 test), weight initialization, inspection, C++ build, training, Python/C++ rollout, CTest, four policy tests (including held-out accuracy and cross-language parity). Held-out MSE rounded to eight decimals was 0.00000000; red/blue targets reached in 6/2 steps in both languages.
- All 15 lab Makefile help commands work. Planned `state` generation rejects with a clear status message.
- Clean removed generated fixtures, trained checkpoints, datasets, build directories and local source caches. Shared venv was preserved. No generated weights or build artifacts packaged.
- Optional ONNX export not executed: onnx, onnxruntime and onnxscript were unavailable in the test environment. No external model downloads or physical robot execution tested.

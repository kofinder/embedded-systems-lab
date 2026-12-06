# ONNX learning workspace

Learn ONNX with one shared development workflow and separate topic-specific labs.

## Workspace layout

Place this `onnx/` directory inside your existing `robotics/` directory. It reuses `robotics/.venvs/onnx/bin/python` and `robotics/third_party/onnxruntime/`. No new virtual environment is created.

```text
robotics/
├── .venvs/onnx/
├── third_party/onnxruntime/
└── onnx/
    ├── common/
    │   ├── project.mk
    │   ├── project.cmake
    │   ├── requirements.txt
    │   └── scripts/
    ├── tensor/
    ├── operator/
    ├── node/
    └── ...
```

## Learning order

| Lab | Topic | Status |
|---|---|---|
| 01 | [tensor](tensor/README.md) | Existing lesson preserved |
| 02 | [operator](operator/README.md) | Scaffold only |
| 03 | [node](node/README.md) | Scaffold only |
| 04 | [attribute](attribute/README.md) | Scaffold only |
| 05 | [io](io/README.md) | Scaffold only |
| 06 | [initializer](initializer/README.md) | Scaffold only |
| 07 | [graph](graph/README.md) | Scaffold only |
| 08 | [model](model/README.md) | Scaffold only |
| 09 | [runtime](runtime/README.md) | Scaffold only |
| 10 | [conversion](conversion/README.md) | Scaffold only |
| 11 | [integrations](integrations/README.md) | Scaffold only |

## Start with Tensor

```bash
cd tensor
make setup
make generate
make inspect
make build
make run
make test
```

`make run MODE=python` works without the C++ SDK. `make run MODE=cpp` requires a successful build. `make clean` deletes only the selected lab's build directory, its named generated ONNX file, and Python cache directories under src. It does not remove the shared environment or SDK.

To use a different SDK or Python executable:

```bash
make build ONNXRUNTIME_ROOT=/path/to/onnxruntime
make setup ONNX_PYTHON=/path/to/venv/bin/python
```

## Shared project contract

The local Makefile declares PROJECT_NAME (same as the lab folder). The local CMakeLists.txt declares LAB_NAME. Both delegate to common/. Shared scripts resolve the lab from the Makefile, never from their own location.

Each lesson implements its own four sources. Use a path relative to the Python source file rather than the shell working directory:

```python
from pathlib import Path
PROJECT_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_DIR / "model" / f"{PROJECT_DIR.name}.onnx"
```

C++ applications receive the model path as argv[1]. CMake builds `<lab>_demo` under the lab's build/ directory. Common dependencies are in common/requirements.txt; optional extra dependencies go in the local lab's requirements.txt. If a future lab needs multiple models or special dependencies, extend its local configuration rather than changing every lab.

## Migration from the original archive

The Tensor source files, learning README and existing tensor.onnx are preserved. The original build directory is deliberately excluded because CMake caches contain machine-specific paths. The old per-lab Tensor scripts and requirements have moved to common/. Back up your current onnx/ directory before replacing it with this archive. Avoid overlaying the archive on old files, since obsolete scripts would remain.

## Validation

Shared command routing and shell syntax are tested. Full inference and compilation require the installed Python ONNX packages and native SDK on your machine.


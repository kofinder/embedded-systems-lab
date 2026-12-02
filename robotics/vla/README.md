# VLA learning workspace

Learn Vision-Language-Action independently of ONNX and VLM. This workspace mirrors the supplied ONNX and VLM project architecture: each topic is an independent lab with a thin Makefile and CMakeLists, shared `common/` infrastructure, `src/` and `model/`. Place it alongside `onnx/` and `vlm/` in your robotics workspace. Neither of those projects is modified or required.

```text
robotics/
├── .venvs/
│   ├── onnx/                  # existing, untouched
│   ├── vlm/                   # existing, untouched
│   └── vla/                   # one separate environment for VLA labs
├── onnx/
├── vlm/
└── vla/
    ├── common/
    │   ├── project.mk
    │   ├── project.cmake
    │   ├── requirements.txt
    │   ├── lab.py / lab.hpp / vla.hpp
    │   ├── verify.py
    │   └── scripts/
    ├── observation/
    │   ├── README.md
    │   ├── Makefile
    │   ├── CMakeLists.txt
    │   ├── expected.txt
    │   ├── model/
    │   └── src/
    │       ├── create_model.py
    │       ├── inspect_model.py
    │       ├── inference.py
    │       └── main.cpp
    ├── state/
    ├── action/
    └── ...
```

## Learning order

| Lab | Topic | Status |
|---|---|---|
| 01 | [observation](observation/README.md) — Observation | Implemented |
| 02 | [state](state/README.md) — Robot state | Planned |
| 03 | [action](action/README.md) — Action | Implemented |
| 04 | [actionspace](actionspace/README.md) — Action space | Planned |
| 05 | [policy](policy/README.md) — Policy | Planned |
| 06 | [trajectory](trajectory/README.md) — Trajectory | Planned |
| 07 | [dataset](dataset/README.md) — Dataset | Planned |
| 08 | [imitation_learning](imitation_learning/README.md) — Imitation learning | Planned |
| 09 | [behavior_cloning](behavior_cloning/README.md) — Behavior cloning | Planned |
| 10 | [action_head](action_head/README.md) — Action head | Planned |
| 11 | [action_chunking](action_chunking/README.md) — Action chunking | Planned |
| 12 | [control_loop](control_loop/README.md) — Control loop | Planned |
| 13 | [tiny_vla](tiny_vla/README.md) — Tiny VLA | Implemented |
| 14 | [vla_inference](vla_inference/README.md) — Pretrained VLA inference | Planned |
| 15 | [integrations](integrations/README.md) — Integration | Planned |

## Start with Observation

Linux/WSL2, Python 3.10+, GNU Make, CMake >=3.16 and C++17 compiler. From `robotics/`:

```bash
cd vla/observation
make setup
make generate
make inspect
make build
make run
make test
```

`make setup` creates/reuses `robotics/.venvs/vla`. Observation and action need only the standard library; Tiny VLA adds NumPy and CPU PyTorch. Use `VLA_PYTHON=/absolute/path/to/python` to reuse a compatible environment (export it once or pass on each make call). Scripts isolate Python from inherited ROS workspace imports. C++ needs no AI runtime. ONNX export is optional in tiny_vla only.

| Command | Purpose |
|---|---|
| `make setup` | Prepare the shared environment |
| `make generate` | Create the lab fixture or initialize the tiny policy |
| `make inspect` | Display fixture/model details |
| `make build` | Compile `<lab>_demo` in the local build directory |
| `make run` | Python then C++ |
| `make run MODE=python` | Python only |
| `make run MODE=cpp` | C++ only |
| `make test` | CTest and numerical parity / policy verification |
| `make clean` | Remove only generated artifacts in this lab |
| `make dataset`, `make train` | Tiny VLA only |
| `make setup-onnx`, `make export` | Optional Tiny VLA ONNX bridge |

`model/` is generated fixture/weights, not a library. Like VLM, foundation labs use editable text fixtures, not trained graphs; `expected.txt` checks the original reference. Planned labs have the same folder structure and clearly reject unimplemented commands. No root Makefile: run commands inside the relevant topic (or `make -C vla/observation ...`).

## Migration

The supplied VLA had a stale root Makefile, an empty observation CMakeLists and nested Python/C++ folders. The observation lesson is now a standalone dependency-free lab; analytical action is separate. The original trained policy, native inference, model export and learning notes are preserved in `tiny_vla/`, with shared native helpers under `common/`. The original actionspace name is preserved. Future lessons are scaffolded, not implemented. No pretrained weights or generated build artifacts ship with this ZIP.

## Future integration

After learning VLA, keep actual robot execution separate from inference and validate units, bounds, coordinate frames, calibration, collision constraints and stop conditions. A full VLA may not be directly exportable to ONNX; test supported components separately. These labs use simulated inputs only.

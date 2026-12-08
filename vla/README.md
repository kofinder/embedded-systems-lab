# VLA learning workspace — 15 lessons

Independent from ONNX and VLM. Extract `vla/` alongside `onnx/` and `vlm/` under `robotics/`. The shared environment is `robotics/.venvs/vla`; native labs use C++17, Make and CMake. The first 12 lessons and 14–15 default paths use only the Python standard library and native C++.

## Study order

| Phase | Lesson | Implementation |
|---|---|---|
| 01 | [observation](01_observation/README.md) | Python/C++ numerical lab |
| 02 | [state](02_state/README.md) | Python/C++ numerical lab |
| 03 | [action](03_action/README.md) | Python/C++ numerical lab |
| 04 | [actionspace](04_actionspace/README.md) | Python/C++ numerical lab |
| 05 | [policy](05_policy/README.md) | Python/C++ numerical lab |
| 06 | [trajectory](06_trajectory/README.md) | Python/C++ numerical lab |
| 07 | [dataset](07_dataset/README.md) | Python/C++ numerical lab |
| 08 | [imitation_learning](08_imitation_learning/README.md) | Python/C++ numerical lab |
| 09 | [behavior_cloning](09_behavior_cloning/README.md) | Python/C++ numerical lab |
| 10 | [action_head](10_action_head/README.md) | Python/C++ numerical lab |
| 11 | [action_chunking](11_action_chunking/README.md) | Python/C++ numerical lab |
| 12 | [control_loop](12_control_loop/README.md) | Python/C++ numerical lab |
| 13 | [tiny_vla](13_tiny_vla/README.md) | Trainable PyTorch policy |
| 14 | [vla_inference](14_vla_inference/README.md) | Offline replay + optional pretrained Python adapter |
| 15 | [integrations](15_integrations/README.md) | Python/C++ numerical lab |

## Start here

```bash
cd 01_observation
make setup
make generate
make inspect
make build
make run
make test
```

Read README → generator → inspector → Python → C++ → tests → experiments. Each numbered folder keeps a stable unnumbered model and executable name. `make run MODE=python` or `MODE=cpp` selects a language. `make clean` removes generated artifacts, not source. `VLA_PYTHON=/absolute/path/to/python` overrides the interpreter. No physical actuator commands are implemented.

## Tiny VLA (13)

```bash
cd 13_tiny_vla
make setup
make dataset
make generate
make train
make inspect
make build
make run
make test
```

Optional `make setup-onnx; make export` exports the tiny policy, not OpenVLA. See lesson README. Lesson 14 has an explicit opt-in pretrained adapter; lesson 15 integrates local educational interfaces and offers an optional ONNX adapter. Neither requires weights or middleware for the default tests.

See [VALIDATION.md](VALIDATION.md) for actual tests and limitations and [MIGRATION_HISTORY.md](MIGRATION_HISTORY.md) for the original archive's historical validation.

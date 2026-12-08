# VLA Learning Lab 13 — Tiny VLA

This is the original supplied VLA starter, reorganized as a dedicated trainable lab. It uses synthetic 8x8 images, two fixed commands, language-gated fusion and a learned linear action head. It is not a full pretrained VLA; the robot is a normalized 2-D point. No physical robot is controlled.

## Commands

```bash
make setup
make dataset
make generate
make inspect
make build
make train
make run
make test
```

`make generate` initializes weights without overwriting existing ones. `make train` trains from the saved dataset and checkpoint. `model/policy.pt` is the PyTorch checkpoint; `model/tiny_vla.csv` is the shared native weight representation (2 rows, four weights and a bias each). C++ uses no Python or inference SDK. Python inference loads the same CSV. Both run simulated trajectories for both supported instructions. `make test` checks CTest, held-out error, action parity, observation checks and convergence. `make clean` resets generated datasets, weights and build files.

## Optional ONNX bridge

Only after training: `make setup-onnx`, then `make export`. This exports the fusion and action head, not the complete VLA pipeline. ONNX is not required for any core target. Export verifies PyTorch/ONNX Runtime Python numerical parity; native C++ still uses CSV weights. This optional export was not executed during the architecture migration.

[Fundamentals](docs/01_fundamentals.md) · [Architecture](docs/02_architecture.md) · [Exercises](docs/03_exercises.md) · [Workspace](../README.md)

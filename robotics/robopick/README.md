# RoboPick

**v0.4.0 — Robot abstraction**

RoboPick is a C++17 and Python application for vision-language-action pick and place. This repository directory is the reference layout for other robotics projects in `embedded-systems-lab`.

## Current implementation

- Backend-independent C++ robot state, position command, limits, hold and gripper helpers; named Panda MuJoCo adapter.
- Native MuJoCo model loading, RAII ownership, home reset, physics stepping and inspection.
- Optional GLFW interactive viewer; headless execution for automated testing.
- Python inspection, deterministic scene generation, optional RGB capture and independent physics smoke test against the same MJCF.
- Custom tabletop environment with three dynamic cubes, a non-colliding target marker and a fixed RGB camera.
- CMake library `robopick::mujoco`, CTest, build presets and seven core Make targets plus `help` and `info`.
- Shared dependencies only: no imports or builds from sibling learning or robotics projects.
- Reserved module directories and configuration templates are scaffolding, not implemented AI or ROS 2 functionality.

## Install in your workspace

Extract the ZIP inside `embedded-systems-lab/robotics/`. Review/merge existing RoboPick files before replacing them; do not create a nested Git repository. Target: Ubuntu Linux, preferably 24.04, x86_64 or aarch64, C++17, CMake 3.21+, Python 3.10+.

```bash
cd ~/workspaces/embedded-systems-lab/robotics/robopick
make help
make info
make setup
make generate
make inspect
make run
make build
make run
make clean
make test
```

Close the viewer (Esc or close window) before the next command. Space pauses, R resets, C toggles the fixed camera, drag rotates/pans, scroll zooms. `make run`, `make inspect`, and `make test` build first. No graphical display is necessary for headless execution:

```bash
make run VIEWER=OFF RUN_ARGS='--headless --steps 1000'
make test VIEWER=OFF
```

## Dependency convention

`WORKSPACE_ROOT` defaults to two levels above this project. Override it if using a different checkout layout. `make setup` checks Ubuntu system packages (may request sudo for missing packages), reuses `.venvs/mujoco` without upgrading it, or creates it if absent. The SDK version is inferred from the existing Python MuJoCo version, falling back to 3.3.7. The SDK is installed in `third_party/mujoco-<version>` if missing. Network access is required on the first setup/generate if dependencies are not already present. The reviewed ZIP retains the local Panda snapshot and its upstream licenses from your uploaded archive; no native SDK binaries are bundled.

```bash
make setup WORKSPACE_ROOT=/path/to/embedded-systems-lab
make build MUJOCO_ROOT=/path/to/mujoco-sdk
```

Use consistent overrides for subsequent commands. See [dependencies](docs/dependencies.md).

`make generate` obtains Panda robot assets from shared `third_party/mujoco_menagerie` and creates a project-local snapshot at `assets/generated/franka_emika_panda/`. It records the upstream revision when available, preserves licenses, and does not overwrite an existing snapshot. Every invocation composes `assets/scenes/workcell.xml` with the local Panda model to regenerate `assets/generated/franka_emika_panda/robopick_scene.xml`. Runtime uses this generated scene. Edit the source template, not the generated file. The upstream Panda home keyframe is extended with cube poses.

`make clean` removes only local build artifacts and caches, preserving external dependencies, generated robot assets, models, and datasets.

## Workcell and camera

The Panda base is at the tabletop height (world z=0). The three 44 mm cubes are free bodies, each 60 g. The yellow target is a visual marker, not a container. The named `overview_rgb` camera is fixed in world coordinates. Expected dimensions are nq=30, nv=27, nu=8: the Panda contributes 9 position/velocity coordinates, and each cube adds 7 position and 6 velocity coordinates.

After `make generate`, optionally capture a 640 x 480 RGB image (requires a working OpenGL context):

```bash
PYTHONPATH=python ../../.venvs/mujoco/bin/python -m robopick.mujoco.capture \
  --model assets/generated/franka_emika_panda/robopick_scene.xml \
  --output outputs/overview.ppm
```

On a headless host, use `MUJOCO_GL=egl` or `MUJOCO_GL=osmesa` only if the corresponding graphics backend is installed. The capture is separate from the headless physics tests; it is not yet a continuous perception pipeline. YAML configuration is descriptive, not loaded by the runtime yet.

## Robot abstraction

```bash
make inspect VIEWER=OFF
make run VIEWER=OFF RUN_ARGS='--robot-demo'
make test VIEWER=OFF
```

The demo sends a small joint-1 position target, closes and opens the gripper, then resets the workcell. It is headless and is not a pick-and-place demo. Arm commands are absolute radians; gripper opening is total finger separation in meters (0–0.08 m), mapped internally to the Panda's 0–255 control range. `hold()` requests measured position, not a safety stop. The adapter is single-threaded and does not own the simulator. See [robot abstraction](docs/robot.md).

The backend-independent C++ tests can be run without MuJoCo:

```bash
cmake -S . -B build/contracts -DROBO_PICK_CONTRACT_ONLY=ON
cmake --build build/contracts
ctest --test-dir build/contracts --output-on-failure
```

## Architecture and implementation status

| Directory | Purpose | Status |
|---|---|---|
| `apps/` | Executable entry points | MuJoCo CLI/viewer implemented |
| `include/robopick/`, `src/` | Native modules | MuJoCo and robot abstraction implemented, other modules reserved |
| `python/robopick/` | Python AI and simulation tools | Inspection, scene generation and optional capture implemented |
| `ros2/src/` | ROS 2 adapter packages | Reserved, not buildable packages yet |
| `assets/` | Local scenes and robot assets | Custom workcell + Panda snapshot generated on demand |
| `configs/` | YAML schemas | Proposed only; current runtime uses CLI |
| `models/`, `datasets/` | Project-local AI artifacts | Reserved |
| `cmake/`, `scripts/`, `requirements/` | Build/dependency automation | Initial setup implemented |
| `tests/` | Native and Python tests | Workcell, robot contracts, adapter and Python state tests implemented |
| `benchmarks/` | Performance measurements | Reserved |
| `docs/` | Architecture and development conventions | Included |

See [workcell](docs/workcell.md), [architecture](docs/architecture.md), [development](docs/development.md), [interfaces](docs/interfaces.md), and [deployment](docs/deployment.md). Empty directories contain `.gitkeep` so they survive Git checkout. Add real files only when implementing a feature.

## Validation status

The starter is a source archive, not a production robot or a fully integrated VLA system. The backend-independent robot library and its contract test compile and pass without MuJoCo. The reviewed archive includes the real Panda meshes, and scene generation was checked against them. Full native adapter compilation, real Panda physics and graphical execution remain unverified because the review environment lacks the native SDK and Python MuJoCo. See `docs/validation.md` for exact checks.

# MuJoCo Robotics Lab

A C++17 robotics learning monorepo: twelve sequential lessons, independent applications, reusable controller/simulation/telemetry headers, numerical validation, and a shared developer command interface.

- [Course index](docs/COURSE.md)
- [Architecture and migration](docs/architecture/README.md)
- [Command reference](docs/commands.md)
- [Original MuJoCo API learning notes](docs/reference/mujoco-api.md)

## Quick start (Ubuntu 24.04)

Install the basic tools if needed:

```bash
sudo apt install build-essential cmake python3
export MUJOCO_HOME="$HOME/.local/opt/mujoco"
export MUJOCO_STUDIO="$MUJOCO_HOME/bin/mujoco_studio"
make doctor
make list
make test
```

Use your existing native MuJoCo installation or your Python wheel; see the dependency notes below. Studio and PlotJuggler are optional, separate GUI tools. No ROS 2, NumPy or SciPy dependency is required for the supplied command-line validator.

```bash
make studio LESSON=01_free_fall  # close the GUI to return to this terminal
make record LESSON=01_free_fall
make plot LESSON=01_free_fall
make analyze LESSON=01_free_fall
```

Or from the selected lesson:

```bash
cd lessons/03_joint_control
make build
make studio
make record MODE=pd
make record MODE=pid
make record MODE=pd_gravity
make plot MODE=pid
make analyze MODE=pid
```

`make run` prints CSV telemetry to stdout; `make record` extracts it atomically into the entry's `results/` directory. The default filename is `MODE.csv` or `simulation.csv`. `OUTPUT=trial.csv` chooses a new filename, not a controller. `make analyze` uses the profile defined in `lesson.mk`; physical checks assume supplied geometry and gains. PD target accuracy is intentionally expected to fail the 0.01 rad requirement. A quadruped fall or other unmet performance requirement is also a meaningful experiment result, not necessarily an integration failure.

## Repository layout

```text
mujoco/
├── CMakeLists.txt          # optional all-target build and CTest
├── CMakePresets.json
├── Makefile                # daily developer interface
├── cmake/                  # SDK discovery and reusable target definitions
├── include/
│   ├── simulator/          # MuJoCo RAII wrapper and simulation helpers
│   ├── controllers/        # engine-independent PD/PID
│   └── telemetry/          # numeric CSV serialization
├── lessons/                # 01–12, each with its own model and main.cpp
├── projects/pendulum/      # your original independent project
├── tools/
│   ├── analysis/           # shared Python validator
│   └── scripts/            # run, record, scaffold, doctor, course checks
├── tests/
│   ├── unit/               # native C++ tests, no MuJoCo required
│   ├── integration/        # command/GUI mock tests
│   └── fixtures/           # immutable original pendulum reference CSV
├── docs/                   # course, commands, architecture and API notes
└── build/                  # generated and ignored
```

Libraries are header-only today. Add `src/` implementation modules when needed rather than creating empty placeholder folders. Keep lesson results local for compatibility; optional centralized experiment output is supported via `RESULTS_DIR`.

## Create an independent project

From the repository root:

```bash
make new PROJECT=my_robot TEMPLATE=03_joint_control
cd projects/my_robot
make check
make studio
make build
make record
make plot
make analyze
```

The generator copies source and model files, not recorded data. It refuses to overwrite existing directories. It selects `PROFILE=generic` for the new project because model-specific reference checks must be reviewed after you change the robot. `MODE` defaults are retained. To create another educational lesson, use `make new LESSON=13_my_lesson TEMPLATE=01_free_fall`.

## Dependencies and build modes

The existing Make commands build the selected entry independently into `build/lessons/<name>` or `build/projects/<name>`, with executable `robot_sim`. This keeps experiments isolated. A root CMake configuration is also provided for an optional combined build with uniquely named targets. Example:

```bash
cmake -S . -B build/all -DMUJOCO_PKG="$MUJOCO_HOME" -DCMAKE_BUILD_TYPE=Debug
cmake --build build/all --parallel
ctest --test-dir build/all --output-on-failure
```

For an existing wheel instead of the native SDK, unset `MUJOCO_HOME` and `MUJOCO_PKG` and set `MUJOCO_PYTHON` to its Python interpreter. The runner looks for `../.venvs/mujoco/bin/python` by default, relative to the workspace root. Explicit `MUJOCO_PKG` takes precedence over `MUJOCO_HOME`. For direct CMake builds use `-DPython3_EXECUTABLE=/path/to/python` for wheel discovery. Run `make clean` before switching SDKs or generators.

For Studio, `MUJOCO_STUDIO` may specify the executable path; the launcher runs from its executable directory with an absolute model path. Keep the asset-path workaround already used on your workstation. Studio is a separate simulation and does **not** execute your C++ controller. For PlotJuggler, `PLOTJUGGLER` can specify its executable/AppImage; auto-launch requires support for `-d`. If unsupported, open the CSV manually. GUI targets are foreground commands.

## Testing and results

`make test` compiles and runs C++ controller and telemetry tests with CTest and exercises workspace command integration using mocks. No native MuJoCo installation is needed. `make test-course` runs all supplied numbered lessons and their numerical validators using a real SDK; it returns failure if an acceptance check fails, including the deliberately inaccurate PD case. `make check` only checks XML syntax and root element; semantic model compilation is performed by MuJoCo itself.

The original PD recording is retained in `projects/pendulum/results/pd.csv` and as an immutable test fixture in `tests/fixtures/pendulum_pd.csv`. New recordings may replace the local results file, but not the fixture. Generated results and build outputs are ignored by Git. Use `OUTPUT` to retain separate experiments. See the [command reference](docs/commands.md) for details.

## Menagerie models

33 model-aware project starters are included. Download the upstream models once with `make menagerie-setup`, then run `make studio PROJECT=unitree_go2` or `make inspect PROJECT=unitree_go2`. See [Menagerie integration](docs/menagerie.md) for setup, scene selection, telemetry, licensing and controller limitations. The shared checkout is not included in this archive.

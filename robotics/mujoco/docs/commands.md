# Developer command reference

From the root, select `LESSON=03_joint_control` or `PROJECT=pendulum`. From an entry directory (`lessons/<name>` or `projects/<name>`), omit the selector. The root default is lesson 03. Legacy `LESSON=pendulum` is accepted for the preserved project.

| Command | Action |
|---|---|
| `make help` | Selected entry and usage |
| `make list` | Discover lessons and projects |
| `make doctor` | Check compiler, CMake, Python, SDK and optional GUIs |
| `make build` | Configure and build selected entry |
| `make run` | Execute simulation, print telemetry |
| `make studio` / `make view` | Open model in separate Studio process |
| `make check` | XML syntax check |
| `make record` | Save numeric CSV atomically |
| `make plot` | Open CSV in PlotJuggler |
| `make analyze` / `make validate` | Validate recorded data |
| `make results` | List result files |
| `make clean` | Remove only selected build directory |
| `make test` | Compiled unit tests plus integration smoke tests |
| `make test-course` | Real SDK course recording and acceptance tests |
| `make new PROJECT=my_robot TEMPLATE=03_joint_control` | Scaffold independent project |
| `make new LESSON=13_new TEMPLATE=01_free_fall` | Scaffold lesson |

Options: `MODE`, `OUTPUT` (simple `.csv` basename), `MODEL` (absolute path or relative to selected entry), `PROFILE`, `RESULTS_DIR` (absolute or relative to invoking directory), `PYTHON` (analysis interpreter). Keep MODE and OUTPUT consistent between record, plot and analyze.

Example comparison:

```bash
cd lessons/03_joint_control
make record MODE=pd
make record MODE=pid
make record MODE=pd_gravity
make plot MODE=pid
make analyze MODE=pid
```

Optional centralized output, from root:

```bash
make record LESSON=03_joint_control MODE=pid RESULTS_DIR=artifacts/03_joint_control
make plot LESSON=03_joint_control MODE=pid RESULTS_DIR=artifacts/03_joint_control
make analyze LESSON=03_joint_control MODE=pid RESULTS_DIR=artifacts/03_joint_control
```

`make clean` preserves results. `make analyze` returns a nonzero status for failed acceptance tests. Review the individual checks rather than treating every failure as a broken application.

## Menagerie

- `make menagerie-setup`: clone or reuse upstream models.
- `make menagerie-version`: print checkout commit.
- `make menagerie-list`: list gallery model IDs.
- `make menagerie-projects`: create missing gallery projects.
- `make menagerie-scenes PROJECT=...`: list XML variants.
- `make model-path PROJECT=...`: show resolved scene.
- `make inspect PROJECT=...`: compile/load model and print inventory.
- `make new PROJECT=experiment MODEL_ID=unitree_go2 TEMPLATE=03_joint_control`: scaffold a fresh project.

See [Menagerie integration](menagerie.md).

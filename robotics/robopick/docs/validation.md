# RoboPick v0.4.0 — reviewed baseline

This audit was performed on the uploaded `robopick.zip`, retaining the application architecture and the actual generated Panda asset snapshot, including upstream license and revision files. No kinematics, control, ONNX, VLM, VLA or ROS 2 features have been added.

## Corrections

- Make defaults to `help`, and `make info` reports resolved workspace paths.
- Setup validates the same interpreter used for inspection and tests, and skips graphics development packages for `VIEWER=OFF`. The shared environments are not upgraded automatically. SDK checks accept `lib`, `lib64`, and `bin` consistently with CMake.
- CMake dependency discovery checks for stale cached paths and reports the chosen library. The build requires CMake 3.21 (consistent with the supplied presets and test command), uses target aliases, and labels tests. Make builds explicitly enable tests and full application mode; test fails when no CTest tests are registered.
- The simulation checks header/runtime MuJoCo version compatibility and detects non-finite states, lost simulation time and changes to bad-state warning counters after each physics step. These new native checks are not yet compiled against the actual SDK.
- Python state tests use explicit checks that remain active with optimized Python.
- Documentation now reflects the included local Panda snapshot. YAML files and the empty future CMake modules are still reserved, not active implementations.

## Executed successfully

- Native backend-independent robot library and contract test: GCC 14.2, C++17, Ninja, Debug and Release. CTest: 1/1 passed in each configuration.
- Python synthetic scene-generation unit test: 1/1 passed.
- `make generate` with the local Panda snapshot: identical SHA-256 hashes before and after for both original `panda.xml` and generated `robopick_scene.xml`.
- XML parse, all 67 referenced meshes present, home keyframe has 30 position entries.
- Python AST parsing, shell syntax, CMake preset listing, Make dry runs, actual default help and info, missing SDK error path, invalid custom Python error path.
- Actual `make clean` removes a local build sentinel and preserves an external sentinel and local generated scene.

## Not verified

The reviewer environment has no MuJoCo SDK, Python MuJoCo or GLFW development package. Attempted installation of MuJoCo 3.3.7 via pip returned no available distribution. Thus the full native build, actual MJCF compilation, physics/adapter tests, RGB rendering, GUI, and installation into the user's shared dependency directories remain unverified. Static XML checks are not physics validation. The original Menagerie snapshot is preserved rather than replaced or upgraded. Initial SDK fallback is still 3.3.7; the user's existing package version will take precedence via Make.

On the workstation:

```bash
make help
make info
make setup VIEWER=OFF
make generate
make test VIEWER=OFF
make inspect VIEWER=OFF
make run VIEWER=OFF RUN_ARGS='--headless --steps 1000'
make setup VIEWER=ON
make run VIEWER=ON
```

The robot contract test can run independently using `cmake -S . -B build/contracts -G Ninja -DROBO_PICK_CONTRACT_ONLY=ON -DCMAKE_BUILD_TYPE=Debug`, `cmake --build build/contracts` and `ctest --test-dir build/contracts --output-on-failure`.

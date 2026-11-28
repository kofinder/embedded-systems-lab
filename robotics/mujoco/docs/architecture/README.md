# Architecture and migration

Application entry points under `lessons/` and `projects/` depend on header-only libraries. `controllers` and `telemetry` do not depend on MuJoCo. `simulator` owns `mjModel` and `mjData`; its lesson helpers adapt MuJoCo state and delegate CSV serialization to telemetry. Physics-specific control and kinematics remain inside the corresponding lessons until a reusable abstraction is justified.

CMake targets: `robotics::controllers`, `robotics::telemetry`, `simulator::simulator`. The reusable CMake helper supports independent `robot_sim` targets and unique combined-build targets (`lessons_03_joint_control`, `projects_pendulum`, etc.). The root Makefile remains the command interface for simulation, GUI and analysis.

![Original MuJoCo API architecture](architecture.png)

## Migration from the uploaded flat workspace

- Numbered directories moved to `lessons/`; original `pendulum/` moved to `projects/pendulum/`.
- Analysis and scripts moved to `tools/`; command integration smoke tests moved to `tests/integration/`.
- Duplicated PD and PID headers consolidated, namespaced under `robotics::controllers`. Their equations and valid-input behavior are unchanged; constructor checks, positive PID timestep checking and reset were added. Update old external code to use `<controllers/PDController.hpp>` / `<controllers/PIDController.hpp>`.
- Existing CSV schemas, lesson modes, XML models and numerical validation profiles retained. Numeric CSV helpers now share an engine-independent writer. The original recording is copied into an immutable test fixture.
- Original API notes and architecture image are retained under `docs/`.
- Generated results remain local by default. Use `RESULTS_DIR` for optional centralized experiments. Full experiment metadata, CI, hardware interfaces and further algorithm libraries are future work.

## Verification boundaries

The C++ controller and CSV tests do not require the MuJoCo SDK. The integration tests check root/local selectors, XML syntax, project scaffolding, mock launch arguments, CSV atomic replacement and the preserved reference dataset. They do not verify actual MuJoCo model compilation, rendering or trajectory accuracy. Run `make doctor`, `make build`, and `make test-course` on the native workstation. PD tracking acceptance is expected to fail; quadruped and other performance checks can also fail legitimately.

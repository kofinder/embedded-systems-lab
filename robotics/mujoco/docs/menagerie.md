# Menagerie integration

Sources: [official repository](https://github.com/google-deepmind/mujoco_menagerie), [MuJoCo Model Gallery](https://mujoco.readthedocs.io/en/stable/models.html).

## Setup

From the repository root:

```bash
make menagerie-setup
make menagerie-version
make menagerie-list
make menagerie-projects
cd projects/agility_cassie
make model-path
make studio
make inspect
make record
make plot
make analyze
```

33 gallery starters are already included. `make menagerie-projects` creates missing starters without overwriting existing projects. `make new PROJECT=agility_cassie TEMPLATE=03_joint_control` creates the starter if it does not already exist. For a new named experiment use `make new PROJECT=cassie_experiment MODEL_ID=agility_cassie TEMPLATE=03_joint_control` at the root. `TEMPLATE` is a reference learning lesson for Menagerie scaffolds, not a copied controller. Ordinary template generation is unchanged. For additional upstream models, use `MODEL_ID` after downloading the repository.

`MENAGERIE_DIR=/absolute/path/to/mujoco_menagerie` overrides the default checkout location. `MENAGERIE_REF=<commit SHA>` can pin the initial clone. Setup does not replace or update an existing checkout. Save the commit printed by `make menagerie-version` with your experiment results. The download may be large. Read each model's upstream README and LICENSE for version requirements and licensing.

## Model variants

`menagerie.json` contains the model ID and optional relative scene path. By default the runner resolves `scene.xml`, falling back only when there is an unambiguous native XML/scene. The original absolute path is passed to Studio and the C++ simulator, preserving upstream includes, meshes, textures and licenses. If no default is available, run `make menagerie-scenes` and choose `make studio MENAGERIE_SCENE=variant.xml` (substitute a listed filename). Persist a selected scene in `menagerie.json`. For a custom local model, use `MODEL=models/scene.xml` for all relevant commands; keep its dependent assets/includes accessible. Do not modify upstream files accidentally.

## Inspect and simulate

`make check` checks XML syntax only. `make inspect` builds the starter, loads the real MJCF and reports joint names, qpos and DOF addresses, actuator transmissions/gain/bias/dynamics types, control limits, sensor dimensions and keyframes. Joint IDs, position addresses, DOF addresses and actuator IDs are not interchangeable.

`MODE=passive` (default) simulates two seconds with no added feedback controller, preserving model defaults. Zero control is not necessarily zero torque: position/velocity servos and muscles have different command semantics. `MODE=keyframe` starts from keyframe zero, including authored controls, if present. Floating-base robots or drones can fall. Neither mode implements stable standing, locomotion, flight, grasping or manipulation. Studio runs independently of C++.

Telemetry records joint position/velocity components, actuator command and scalar actuator force, sensor components, contacts and time approximately every 10 ms. Free and ball joint positions include quaternion components. Actuator force is not necessarily joint torque. Generic validation checks timestamps and finite numbers, not successful control or fidelity to real hardware. Develop robot-specific policies in `src/main.cpp` and add performance/physics tests.

## Verification

`make test` includes the original unit and integration tests and Menagerie fixture tests (synthetic XML and mocked executables; no download required). Use `make inspect PROJECT=...` and `make studio PROJECT=...` on your workstation to verify actual model loading and rendering. Native SDK compatibility and plugin requirements vary by model.

# Architecture

RoboPick is a standalone modular application in a monorepo. Only installed dependencies are shared: `.venvs/`, `third_party/`, and system libraries. No application code from sibling projects is imported. All runtime code, adapters, scenes, configurations, datasets and model artifacts are local.

## Module boundaries

| Module | Responsibility | Intended dependencies |
|---|---|---|
| core | Types, configuration, contracts | Standard library |
| robot | Robot state and backend contract | core |
| mujoco | Physics, camera rendering, simulation backend | core, robot, MuJoCo |
| kinematics | FK, IK, Jacobian | core, robot, Eigen |
| control | Motion commands, limits, validation | core, robot, kinematics |
| perception | Images and observations | core, robot, OpenCV as needed |
| onnx | Tensor/session/inference adapter | core, ONNX Runtime |
| vlm | Image and language features | perception, onnx |
| vla | Action policy | core, perception, vlm, onnx |
| apps | Compose modules, own runtime lifecycle | Required modules |
| ROS 2 adapters | Transport and launch | Installed native libraries / local Python package, ROS 2 |

These are intended boundaries, not a claim that all libraries exist. Use `robopick::<module>` CMake aliases. The implemented target is `robopick::mujoco`. Keep ROS 2 out of core libraries; add install/export rules when the first ROS adapter is implemented. Avoid cyclic dependencies and avoid replicating application logic in ROS nodes.

Python owns model development, training, export and offline evaluation; C++ owns native simulation, control and runtime inference. Both use the same assets and versioned observation/action contract. Do not import modules from the root learning projects. Use separate Python processes when dependency environments conflict.

## Runtime pipeline (target)

```text
Image + language instruction + robot state
                 |
           Observation
                 |
         VLM / VLA policy (ONNX Runtime)
                 |
           Action validation
                 |
          Cartesian / joint control
                 |
            Robot interface
                 |
         MuJoCo / future hardware
                 |
           Sensor feedback
```

ROS 2 transports observations and actions between processes when enabled; it is not an obligatory dependency of the simulator. Target initial simulation: Panda, fixed end-effector orientation, colored blocks, target area, RGB camera. Proposed loop frequencies: physics 500 Hz, control 100–250 Hz, image 30 Hz, policy 5–10 Hz. These are not measured performance guarantees.

## Status and reuse

The current implementation is the MuJoCo engine, viewer, inspection, custom workcell generation, optional RGB capture and tests. Reserved folders do not contain working modules. For RoboSort/RoboNav/RoboGrasp/RoboMobile/RoboAssist, adopt the same top-level conventions, rename the namespace/package/targets and implement only the modules relevant to the task.

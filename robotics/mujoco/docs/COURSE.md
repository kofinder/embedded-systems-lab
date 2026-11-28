# Course — twelve lessons

Start each lesson in its directory or select it from the root with `LESSON=<name>`. Read its README, inspect the model using `make studio`, record data, plot and validate. The GUI uses the MJCF independently; it does not run the C++ controller.

| Lesson | Objective |
|---|---|
| [01 Free fall](../lessons/01_free_fall/README.md) | Gravity and numerical integration |
| [02 Pendulum](../lessons/02_pendulum/README.md) | Passive rotation, energy and damping |
| [03 Joint control](../lessons/03_joint_control/README.md) | PD, PID and gravity compensation |
| [04 Double pendulum](../lessons/04_double_pendulum/README.md) | Coupled dynamics and energy |
| [05 Robot arm](../lessons/05_robot_arm/README.md) | Forward kinematics |
| [06 Inverse kinematics](../lessons/06_inverse_kinematics/README.md) | Jacobians and damped least squares |
| [07 Trajectory tracking](../lessons/07_trajectory_tracking/README.md) | Quintic trajectory and tracking |
| [08 Gripper](../lessons/08_gripper/README.md) | Simplified contact-force fixture |
| [09 Mobile robot](../lessons/09_mobile_robot/README.md) | Ideal no-slip odometry |
| [10 Quadruped](../lessons/10_quadruped/README.md) | Introductory standing and trot experiments |
| [11 Humanoid](../lessons/11_humanoid/README.md) | Supported-body task coordination |
| [12 MPC](../lessons/12_mpc/README.md) | Discrete finite-horizon control |

The supplied introductory models are not production-ready robot controllers. Lessons 10–11 do not guarantee stable floating-base locomotion or balance. Validation tolerances are lesson-specific learning objectives.

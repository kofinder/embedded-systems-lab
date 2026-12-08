# Robot abstraction — v0.4.0

The application owns `Simulation`. `MuJoCoRobot` borrows it, resolves joint and actuator names at construction, and implements `RobotInterface`. The interface and `robopick::robot` library have no MuJoCo dependency. `robopick::mujoco` depends on the contract library, not the reverse.

```
RobotInterface <- MuJoCoRobot -> Simulation -> MuJoCo SDK
       ^
future controller / policy / ROS 2 adapter
```

## Contract

| Field | Shape | Units |
|---|---|---|
| time_s | scalar | simulation seconds |
| position_rad | 7 | radians, joint1..joint7 |
| velocity_rad_s | 7 | radians per second |
| finger_position_m | 2 | meters, finger_joint1..2 |
| finger_velocity_m_s | 2 | meters per second |
| gripper_width_m | scalar | meters, sum of finger positions |

`RobotCommand` contains absolute arm position targets and requested total gripper opening. Velocity is a measured state only. Commands must be complete; construct a hold command from the current state before changing one field. A zero-initialized command is not necessarily valid for the Panda. No Cartesian or torque mode yet.

`write()` rejects non-finite or out-of-range targets before writing any controls. Arm limits are intersections of joint and actuator control limits. `hold()` clamps measured overshoot to those limits and requests a position hold. It is not an emergency stop or a collision avoidance system. `reset()` resets the entire simulation, including object poses, time and controls. The application owns stepping. Do not read/write concurrently with stepping or viewer access; no thread safety provided.

For the supported Panda snapshot, gripper control is `width_m / 0.08 * 255`: 0 m -> 0; 0.04 m -> 127.5; 0.08 m -> 255. This is a desired opening, not a guarantee of measured opening during contact. `actuator8` operates on the `split` tendon; the adapter validates names, joint types, actuator transmission and expected ranges. It is specific to the Menagerie Panda position actuator convention, not arbitrary MuJoCo robots. Reference: https://github.com/google-deepmind/mujoco_menagerie/blob/main/franka_emika_panda/panda.xml

## Example

```cpp
robopick::Simulation sim(model_path);
robopick::MuJoCoRobot panda(sim);
robopick::RobotInterface& robot = panda;
auto command = robopick::hold_command(robot.read(), robot.limits());
robopick::Gripper::close(command, robot.limits());
robot.write(command);
sim.step(1000);
auto state = robot.read();
```

Python `robopick.robot.state.read_state` mirrors the state fields for inspection and future datasets. It does not send commands or duplicate native control logic. Both use the same project-local MJCF.

## Next

FK, IK, named TCP site, joint trajectory generation and Cartesian control. ROS 2 and AI integration are not yet implemented. The current positional limits do not enforce velocities, accelerations, collision avoidance or physical hardware safety.

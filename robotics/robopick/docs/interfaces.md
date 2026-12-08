# Interfaces

Implemented in v0.4.0: `RobotState`, `RobotCommand`, `RobotLimits`, `RobotInterface`, and `MuJoCoRobot`. See [robot abstraction](robot.md) for exact units and behavior.

Future contracts:
- Observation: timestamp, RGB image and shape/layout, instruction or tokens, RobotState.
- Action: bounded Cartesian delta (meters) in an explicitly identified frame and gripper command.
- PolicyInterface: initialize, predict observation-to-action, reset.

Keep ownership, units, frames, timestamps, shapes, normalization and model versions explicit. Future controller must validate freshness, velocity/acceleration and collision constraints. ROS 2 adapters translate contracts without duplicating their semantics.

Proposed ROS names: `/robopick/instruction`, `/robopick/policy/action`, `/robopick/joint_command`, `/robopick/joint_states`, `/robopick/camera/image_raw`. Define QoS and message types when implementing adapters. No topics exist yet.

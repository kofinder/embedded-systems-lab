#pragma once
#include "robopick/robot/robot_state.hpp"

namespace robopick {
struct Range {
    double min{};
    double max{};
};

struct RobotLimits {
    std::array<Range, kArmDof> position_rad{};
    Range gripper_width_m{};
};

// Absolute position targets. No torque/velocity command mode in this release.
struct RobotCommand {
    ArmVector position_rad{};
    double gripper_width_m{};
};

// Reject invalid commands as a whole, before touching any actuator.
void validate_command(const RobotCommand& command, const RobotLimits& limits);
RobotCommand hold_command(const RobotState& state, const RobotLimits& limits);
}  // namespace robopick

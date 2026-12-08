#include "robopick/robot/gripper.hpp"
#include <cmath>
#include <stdexcept>

namespace robopick {
void Gripper::set_width(RobotCommand& command, const RobotLimits& limits, double width_m) {
    const auto range = limits.gripper_width_m;
    if (!std::isfinite(width_m) || !std::isfinite(range.min) || !std::isfinite(range.max) ||
        width_m < range.min || width_m > range.max)
        throw std::invalid_argument("Invalid gripper width");
    command.gripper_width_m = width_m;
}
void Gripper::open(RobotCommand& command, const RobotLimits& limits) {
    set_width(command, limits, limits.gripper_width_m.max);
}
void Gripper::close(RobotCommand& command, const RobotLimits& limits) {
    set_width(command, limits, limits.gripper_width_m.min);
}
}  // namespace robopick

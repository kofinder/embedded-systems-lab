#include "robopick/robot/robot_command.hpp"
#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <string>

namespace robopick {
namespace {
void check_range(const Range& range) {
    if (!std::isfinite(range.min) || !std::isfinite(range.max) || range.min > range.max)
        throw std::invalid_argument("Invalid robot limits");
}
void check(double value, const Range& range, const std::string& label) {
    check_range(range);
    if (!std::isfinite(value) || value < range.min || value > range.max)
        throw std::invalid_argument(label + " outside finite position limits");
}
double bounded(double value, const Range& range) {
    check_range(range);
    if (!std::isfinite(value)) throw std::invalid_argument("Cannot hold non-finite robot state");
    return std::clamp(value, range.min, range.max);
}
}  // namespace

void validate_command(const RobotCommand& command, const RobotLimits& limits) {
    for (std::size_t i = 0; i < kArmDof; ++i)
        check(command.position_rad[i], limits.position_rad[i], "Joint " + std::to_string(i + 1));
    check(command.gripper_width_m, limits.gripper_width_m, "Gripper width");
}

RobotCommand hold_command(const RobotState& state, const RobotLimits& limits) {
    RobotCommand command;
    for (std::size_t i = 0; i < kArmDof; ++i)
        command.position_rad[i] = bounded(state.position_rad[i], limits.position_rad[i]);
    command.gripper_width_m = bounded(state.gripper_width_m, limits.gripper_width_m);
    return command;
}
}  // namespace robopick

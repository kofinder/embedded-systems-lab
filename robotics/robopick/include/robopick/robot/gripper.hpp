#pragma once
#include "robopick/robot/robot_command.hpp"

namespace robopick {
// Helpers edit a complete command; they never bypass robot validation.
class Gripper {
public:
    static void open(RobotCommand& command, const RobotLimits& limits);
    static void close(RobotCommand& command, const RobotLimits& limits);
    static void set_width(RobotCommand& command, const RobotLimits& limits, double width_m);
};
}  // namespace robopick

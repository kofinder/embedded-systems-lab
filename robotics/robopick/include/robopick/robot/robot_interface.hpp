#pragma once
#include "robopick/robot/robot_command.hpp"

namespace robopick {
class RobotInterface {
public:
    virtual ~RobotInterface() = default;
    virtual RobotState read() const = 0;
    virtual const RobotLimits& limits() const noexcept = 0;
    virtual void write(const RobotCommand& command) = 0;
    virtual void reset() = 0;
    // Position hold, not a hardware emergency stop.
    virtual void hold() = 0;
};
}  // namespace robopick

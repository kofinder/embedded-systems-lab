#pragma once
#include <array>
#include <cstddef>

namespace robopick {
inline constexpr std::size_t kArmDof = 7;
using ArmVector = std::array<double, kArmDof>;

struct RobotState {
    double time_s{};                   // Simulation clock, not wall time
    ArmVector position_rad{};
    ArmVector velocity_rad_s{};
    std::array<double, 2> finger_position_m{};
    std::array<double, 2> finger_velocity_m_s{};
    double gripper_width_m{};          // Sum of the two finger positions
};
}  // namespace robopick

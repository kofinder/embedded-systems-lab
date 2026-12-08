#include "robopick/robot/gripper.hpp"
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
template<class F> void rejects(F action) {
    try { action(); } catch (const std::invalid_argument&) { return; }
    throw std::runtime_error("Expected invalid_argument");
}
}
int main() {
    try {
        using namespace robopick;
        RobotLimits limits;
        limits.position_rad.fill({-1, 1});
        limits.gripper_width_m = {0, 0.08};
        RobotState state;
        state.position_rad[0] = 1.001;
        state.gripper_width_m = 0.081;
        auto command = hold_command(state, limits);
        require(command.position_rad[0] == 1 && command.gripper_width_m == 0.08, "Hold clamps measured overshoot");
        validate_command(command, limits);
        Gripper::close(command, limits);
        require(command.gripper_width_m == 0, "Close targets zero width");
        Gripper::open(command, limits);
        require(command.gripper_width_m == 0.08, "Open targets max width");
        Gripper::set_width(command, limits, 0.04);
        rejects([&] { Gripper::set_width(command, limits, -0.01); });
        require(command.gripper_width_m == 0.04, "Invalid width leaves command unchanged");
        command.position_rad[6] = 2;
        rejects([&] { validate_command(command, limits); });
        command.position_rad[6] = std::numeric_limits<double>::quiet_NaN();
        rejects([&] { validate_command(command, limits); });
        command.position_rad[6] = 0;
        command.gripper_width_m = std::numeric_limits<double>::infinity();
        rejects([&] { validate_command(command, limits); });
        state.position_rad[0] = std::numeric_limits<double>::quiet_NaN();
        rejects([&] { hold_command(state, limits); });
        limits.position_rad[0] = {1, -1};
        rejects([&] { hold_command(RobotState{}, limits); });
        std::cout << "[PASS] Robot contracts, hold, gripper, invalid inputs\n";
        return 0;
    } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}

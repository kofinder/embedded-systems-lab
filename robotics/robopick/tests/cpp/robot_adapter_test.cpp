#include "robopick/mujoco/mujoco_robot.hpp"
#include "robopick/robot/gripper.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
    std::cout << "[PASS] " << message << '\n';
}
}
int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Expected workcell model path");
        robopick::Simulation simulation(argv[1]);
        robopick::MuJoCoRobot adapter(simulation);
        robopick::RobotInterface& robot = adapter;
        const auto& m = simulation.model();
        const auto& d = simulation.data();
        const auto initial = robot.read();
        require(std::abs(initial.gripper_width_m - 0.08) < 1e-8, "Home gripper width is 80 mm");
        const std::vector<mjtNum> initial_qpos(d.qpos, d.qpos + m.nq);
        const std::vector<mjtNum> initial_ctrl(d.ctrl, d.ctrl + m.nu);
        auto command = robopick::hold_command(initial, robot.limits());
        command.position_rad[0] += 0.1;
        robopick::Gripper::set_width(command, robot.limits(), 0.04);
        robot.write(command);
        for (std::size_t i = 0; i < robopick::kArmDof; ++i) {
            const auto name = "actuator" + std::to_string(i+1);
            const int a = mj_name2id(&m, mjOBJ_ACTUATOR, name.c_str());
            require(a >= 0 && std::abs(d.ctrl[a] - command.position_rad[i]) < 1e-10, "Arm target mapped by actuator name");
        }
        const int grip = mj_name2id(&m, mjOBJ_ACTUATOR, "actuator8");
        require(grip >= 0 && std::abs(d.ctrl[grip] - 127.5) < 1e-8, "40 mm width maps to 127.5");
        require(std::equal(initial_qpos.begin(), initial_qpos.end(), d.qpos), "Write does not teleport robot or objects");
        const std::vector<mjtNum> accepted(d.ctrl, d.ctrl + m.nu);
        auto invalid = command;
        invalid.position_rad[0] = 0;
        invalid.position_rad[6] = std::numeric_limits<double>::quiet_NaN();
        bool rejected = false;
        try { robot.write(invalid); } catch (const std::invalid_argument&) { rejected = true; }
        require(rejected && std::equal(accepted.begin(), accepted.end(), d.ctrl), "Invalid command rejected atomically");
        for (int i = 0; i < 1000; ++i) {
            simulation.step();
            if (!simulation.finite()) throw std::runtime_error("Non-finite state");
        }
        const auto moved = robot.read();
        require(std::abs(moved.time_s - 1000*m.opt.timestep) < 1e-8, "Read returns simulation timestamp");
        require(std::abs(moved.position_rad[0] - command.position_rad[0]) < 0.06, "Arm follows small position target");
        require(std::abs(moved.gripper_width_m - 0.04) < 0.015, "Gripper follows half-open target");
        robot.hold();
        auto held = robopick::hold_command(moved, robot.limits());
        require(std::abs(d.ctrl[grip] - held.gripper_width_m / 0.08 * 255) < 1e-8, "Hold targets measured width");
        robot.reset();
        require(std::equal(initial_qpos.begin(), initial_qpos.end(), d.qpos) &&
                std::equal(initial_ctrl.begin(), initial_ctrl.end(), d.ctrl) && d.time == initial.time_s,
                "Reset restores whole workcell and control targets");
        return 0;
    } catch (const std::exception& e) { std::cerr << "[FAIL] " << e.what() << '\n'; return 1; }
}

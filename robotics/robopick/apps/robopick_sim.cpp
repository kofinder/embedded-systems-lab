#include "robopick/mujoco/simulator.hpp"
#include "robopick/mujoco/mujoco_robot.hpp"
#include "robopick/robot/gripper.hpp"
#include <algorithm>
#ifdef ROBO_PICK_HAS_VIEWER
#include "robopick/mujoco/viewer.hpp"
#endif

#include <cmath>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
void demo(robopick::Simulation& simulation, robopick::RobotInterface& robot) {
    auto initial = robot.read();
    auto command = robopick::hold_command(initial, robot.limits());
    const auto limit = robot.limits().position_rad[0];
    command.position_rad[0] = std::clamp(command.position_rad[0] + 0.10, limit.min, limit.max);
    auto advance = [&] {
        for (int i = 0; i < 1000; ++i) {
            const auto before = simulation.data().time;
            simulation.step();
            if (!simulation.finite() || simulation.data().time <= before)
                throw std::runtime_error("Invalid simulation during robot demo");
        }
    };
    robot.write(command);
    advance();
    std::cout << "Joint 1: " << initial.position_rad[0] << " -> " << robot.read().position_rad[0] << " rad\n";
    robopick::Gripper::close(command, robot.limits());
    robot.write(command);
    advance();
    std::cout << "Closed gripper: " << robot.read().gripper_width_m << " m\n";
    robopick::Gripper::open(command, robot.limits());
    robot.write(command);
    advance();
    std::cout << "Opened gripper: " << robot.read().gripper_width_m << " m\n";
    robot.reset();
    std::cout << "Robot demo completed; reset to home\n";
}
}  // namespace

int main(int argc, char** argv) {
    try {
        std::string model = ROBO_PICK_DEFAULT_MODEL;
        bool inspect = false, headless = false, steps_set = false, robot_demo = false;
        std::size_t steps = 1000;
        for (int i = 1; i < argc; ++i) {
            const std::string arg = argv[i];
            if (arg == "--help" || arg == "-h") {
                std::cout << "Usage: robopick [--model path] [--inspect | --robot-demo | --headless [--steps N]]\n";
                return 0;
            } else if (arg == "--inspect") inspect = true;
            else if (arg == "--robot-demo") robot_demo = true;
            else if (arg == "--headless") headless = true;
            else if (arg == "--model" && i + 1 < argc) model = argv[++i];
            else if (arg == "--steps" && i + 1 < argc) {
                const std::string value = argv[++i];
                if (value.empty() || value.find_first_not_of("0123456789") != std::string::npos)
                    throw std::invalid_argument("--steps requires a positive integer");
                const auto count = std::stoull(value);
                if (count == 0 || count > 100000000) throw std::invalid_argument("--steps out of range");
                steps = static_cast<std::size_t>(count);
                steps_set = true;
            } else throw std::invalid_argument("Unknown or incomplete option: " + arg);
        }
        if ((int(inspect) + int(headless) + int(robot_demo) > 1) || (steps_set && !headless))
            throw std::invalid_argument("Use exactly one of --inspect, --robot-demo, --headless [--steps N]");
        robopick::Simulation simulation(model);
        if (inspect) {
            simulation.inspect(std::cout);
            robopick::MuJoCoRobot robot(simulation);
            robot.inspect(std::cout);
        } else if (robot_demo) {
            robopick::MuJoCoRobot robot(simulation);
            demo(simulation, robot);
        }
        else if (headless) {
            for (std::size_t i = 0; i < steps; ++i) {
                const auto before = simulation.data().time;
                simulation.step();
                if (!simulation.finite() || simulation.data().time <= before)
                    throw std::runtime_error("Invalid simulation state or time");
            }
            std::cout << "Headless simulation completed: " << steps << " steps, "
                      << simulation.data().time << " s simulated\n";
        } else {
#ifdef ROBO_PICK_HAS_VIEWER
            robopick::run_viewer(simulation);
#else
            throw std::runtime_error("Viewer disabled. Use --headless or rebuild with VIEWER=ON.");
#endif
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "RoboPick error: " << error.what() << '\n';
        return 1;
    }
}

#include "robopick/mujoco/simulator.hpp"

#include <cmath>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
    std::cout << "[PASS] " << message << '\n';
}
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Expected path to RoboPick scene");
        robopick::Simulation simulation(argv[1]);
        const auto& model = simulation.model();
        const auto& data = simulation.data();
        require(model.nq == 30 && model.nv == 27 && model.nu == 8, "Workcell dimensions: nq=30, nv=27, nu=8");
        const int home = mj_name2id(&model, mjOBJ_KEY, "home");
        require(home >= 0, "Home keyframe exists");
        bool home_matches = true;
        for (int i = 0; i < model.nq; ++i)
            home_matches &= std::abs(data.qpos[i] - model.key_qpos[home * model.nq + i]) < 1e-10;
        for (int i = 0; i < model.nu; ++i)
            home_matches &= std::abs(data.ctrl[i] - model.key_ctrl[home * model.nu + i]) < 1e-10;
        require(home_matches, "Home position and controls initialized");
        require(simulation.finite(), "Initial state is finite");
        require(mj_name2id(&model, mjOBJ_CAMERA, "overview_rgb") >= 0, "Named RGB camera exists");
        require(mj_name2id(&model, mjOBJ_GEOM, "tabletop") >= 0, "Workbench exists");
        const int target = mj_name2id(&model, mjOBJ_GEOM, "target_area");
        require(target >= 0 && model.geom_contype[target] == 0 && model.geom_conaffinity[target] == 0,
                "Target is a non-colliding marker");
        const char* cubes[] = {"red_cube", "green_cube", "blue_cube"};
        for (int i = 0; i < 3; ++i) {
            const int id = mj_name2id(&model, mjOBJ_BODY, cubes[i]);
            require(id >= 0, "Cube body exists");
            const int joint = model.body_jntadr[id];
            require(model.body_jntnum[id] == 1 && joint >= 0 && model.jnt_type[joint] == mjJNT_FREE &&
                    model.jnt_qposadr[joint] == 9 + 7*i, "Cube free joint has expected address");
            require(std::abs(data.xpos[3*id+2] - 0.023) < 1e-8, "Cube starts just above tabletop");
        }

        const std::vector<mjtNum> initial(data.qpos, data.qpos + model.nq);
        const double start = data.time;
        for (int i = 0; i < 1000; ++i) {
            simulation.step();
            if (!simulation.finite()) throw std::runtime_error("Non-finite state during stepping");
        }
        require(std::abs(data.time - start - 1000 * model.opt.timestep) < 1e-8,
                "1000 steps advance simulation by expected time");
        require(data.warning[mjWARN_BADQPOS].number == 0 &&
                data.warning[mjWARN_BADQVEL].number == 0 &&
                data.warning[mjWARN_BADQACC].number == 0, "No unstable-state warnings");
        for (const char* cube : cubes) {
            const int id = mj_name2id(&model, mjOBJ_BODY, cube);
            require(std::abs(data.xpos[3*id+2] - 0.022) < 0.008, "Cube settles on tabletop");
        }
        simulation.reset();
        bool reset_matches = std::abs(data.time - start) < 1e-10;
        for (int i = 0; i < model.nq; ++i) reset_matches &= std::abs(data.qpos[i] - initial[i]) < 1e-10;
        require(reset_matches, "Reset restores home state and time");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "[FAIL] " << error.what() << '\n';
        return 1;
    }
}


#include <mujoco/mujoco.h>

#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Usage: robot_sim model.xml\n";
        return 1;
    }

    char error[1024] = {};

    mjModel* model = mj_loadXML(
        argv[1], nullptr, error, sizeof(error)
    );

    if (!model) {
        std::cerr << "Model error: " << error << '\n';
        return 1;
    }

    mjData* data = mj_makeData(model);

    if (!data) {
        mj_deleteModel(model);
        return 1;
    }

    const int joint = mj_name2id(
        model, mjOBJ_JOINT, "shoulder"
    );

    const int motor = mj_name2id(
        model, mjOBJ_ACTUATOR, "shoulder_motor"
    );

    if (joint < 0 || motor < 0) {
        std::cerr << "Joint or motor not found\n";
        mj_deleteData(data);
        mj_deleteModel(model);
        return 1;
    }

    const int qpos = model->jnt_qposadr[joint];
    const int dof = model->jnt_dofadr[joint];

    constexpr double kp = 15.0;
    constexpr double kd = 2.0;

    std::cout << "MuJoCo: "
              << mj_versionString() << '\n';

    std::cout << "Joints: " << model->njnt
              << ", Motors: " << model->nu << '\n';

    // Run 3000 simulation steps
    for (int i = 0; i < 3000; ++i) {
        const double target =
            0.4 * std::sin(2.0 * data->time);

        const double position = data->qpos[qpos];
        const double velocity = data->qvel[dof];

        // PD controller
        const double torque = std::clamp(
            kp * (target - position)
                - kd * velocity,
            -10.0, 10.0
        );

        data->ctrl[motor] = torque;

        // Advance physics
        mj_step(model, data);

        if (i % 500 == 0) {
            std::cout << std::fixed
                      << std::setprecision(3)
                      << "Time: " << data->time
                      << " Target: " << target
                      << " Position: " << position
                      << " Torque: " << torque
                      << '\n';
        }
    }

    mj_deleteData(data);
    mj_deleteModel(model);

    return 0;
}

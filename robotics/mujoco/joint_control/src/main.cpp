#include <simulator/helpers.hpp>

#include <cmath>
#include <exception>
#include <iomanip>
#include <iostream>

int main(int argc, char** argv) {
    try {
        simulator::Simulator sim{simulator::path_from_args(argc, argv)};
        const int qpos = sim.qadr("shoulder");
        const int dof = sim.vadr("shoulder");
        const int motor = sim.motor("shoulder_motor");

        constexpr double kp = 15.0;
        constexpr double kd = 2.0;

        std::cout << "MuJoCo: "
                  << mj_versionString() << '\n';

        std::cout << "Joints: " << sim.m->njnt
                  << ", Motors: " << sim.m->nu << '\n';

        std::cout << std::fixed << std::setprecision(12)
                  << "time,target,position,velocity,error,torque\n";

        // Run 3000 simulation steps
        for (int i = 0; i < 3000; ++i) {
            const double target =
                0.4 * std::sin(2.0 * sim.d->time);

            const double position = sim.d->qpos[qpos];
            const double velocity = sim.d->qvel[dof];

            // PD controller
            const double torque = std::clamp(
                kp * (target - position)
                    - kd * velocity,
                -10.0, 10.0
            );

            sim.d->ctrl[motor] = torque;

            std::cout << sim.d->time << ',' << target << ',' << position << ','
                      << velocity << ',' << target - position << ',' << torque << '\n';
            sim.step();
        }
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}

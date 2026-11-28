#include <simulator/helpers.hpp>
#include "PDController.hpp"
#include "PIDController.hpp"
#include <cmath>
#include <exception>
#include <iomanip>
#include <iostream>
#include <string>

using namespace simulator;

int main(int argc, char** argv) {
    try {
        Simulator sim{path_from_args(argc, argv)};
        const std::string mode = argc > 2 ? argv[2] : "pd";
        if (mode != "pd" && mode != "pid" && mode != "pd_gravity")
            throw std::runtime_error("Choose mode: pd, pid or pd_gravity");
        banner("Pendulum Simulation", sim);
        const int qadr = sim.qadr("shoulder");
        const int vadr = sim.vadr("shoulder");
        const int actuator = sim.motor("shoulder_motor");
        constexpr double target = 0.8;
        constexpr double kp = 20.0, kd = 2.0, ki = 10.0;
        const double dt = sim.m->opt.timestep;
        const double low = sim.m->actuator_ctrlrange[2 * actuator];
        const double high = sim.m->actuator_ctrlrange[2 * actuator + 1];
        PDController pd(kp, kd, low, high);
        PIDController pid(kp, ki, kd, low, high);
        sim.d->qpos[qadr] = 0.0;
        sim.d->qvel[vadr] = 0.0;
        sim.forward();
        std::cerr << "Controller: " << mode << " | Initial shoulder angle: "
                  << sim.d->qpos[qadr] << '\n';
        std::cout << std::fixed << std::setprecision(12)
                  << "time,target,position,velocity,error,torque\n";
        const int steps = static_cast<int>(std::llround(16.0 / dt));
        for (int i = 0; i < steps; ++i) {
            const double position = sim.d->qpos[qadr];
            const double velocity = sim.d->qvel[vadr];
            const double error = target - position;
            double torque;
            if (mode == "pid") {
                torque = pid.update(target, position, velocity, dt);
            } else if (mode == "pd_gravity") {
                sim.forward();
                torque = std::clamp(kp * error - kd * velocity + sim.d->qfrc_bias[vadr], low, high);
            } else {
                torque = pd.update(target, position, velocity);
            }
            sim.d->ctrl[actuator] = torque;
            std::cout << sim.d->time << ',' << target << ',' << position << ','
                      << velocity << ',' << error << ',' << torque << '\n';
            sim.step();
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
    return 0;
}

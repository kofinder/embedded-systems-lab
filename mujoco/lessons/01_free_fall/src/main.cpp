#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) {
    try {
        Simulator sim{path_from_args(argc, argv)};
        const int body = sim.body("ball");
        // Free-joint qpos: XYZ then quaternion; qvel starts with linear XYZ.
        const int v = sim.vadr("ball_joint");
        const double z0 = sim.d->qpos[sim.qadr("ball_joint") + 2];
        const double g = sim.m->opt.gravity[2];
        const int n = steps(sim, 1.0);
        telemetry("time,height_m,velocity_z,acceleration_z,ideal_height,ideal_velocity,contacts");
        for (int i = 0; i <= n; ++i) {
            sim.forward(); // Update derived quantities at the logged state.
            const double t = sim.d->time;
            row(t, sim.d->xpos[3 * body + 2], sim.d->qvel[v + 2],
                sim.d->qacc[v + 2], z0 + .5*g*t*t, g*t, sim.d->ncon);
            if (i < n) sim.step();
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n'; return 1;
    }
}

#include <simulator/lesson_tools.hpp>
#include <string>
using namespace simulator;
int main(int argc, char** argv) {
    try {
        Simulator sim{path_from_args(argc, argv)};
        const std::string mode = argc > 2 ? argv[2] : "damped";
        if (mode != "damped" && mode != "undamped")
            throw std::runtime_error("Choose MODE=damped or MODE=undamped");
        const int q = sim.qadr("shoulder"), v = sim.vadr("shoulder");
        const int tip = sim.site("tip");
        const int key = mj_name2id(sim.m, mjOBJ_KEY, "released");
        if (key < 0) throw std::runtime_error("Missing released keyframe");
        mj_resetDataKeyframe(sim.m, sim.d, key);
        if (mode == "undamped") sim.m->dof_damping[v] = 0;
        const double damping = sim.m->dof_damping[v];
        const int n = steps(sim, 10.0);
        telemetry("time,position,velocity,acceleration,tip_x,tip_z,potential,kinetic,energy,dissipated,energy_balance,contacts");
        double dissipated = 0, prev_power = 0, prev_time = 0;
        for (int i = 0; i <= n; ++i) {
            sim.forward();
            mj_energyPos(sim.m, sim.d);
            mj_energyVel(sim.m, sim.d);
            const double t = sim.d->time, speed = sim.d->qvel[v];
            const double power = damping*speed*speed;
            if (i) dissipated += .5*(power + prev_power)*(t-prev_time);
            prev_power = power; prev_time = t;
            const double energy = sim.d->energy[0] + sim.d->energy[1];
            const auto* p = sim.d->site_xpos + 3*tip;
            row(t, sim.d->qpos[q], speed, sim.d->qacc[v], p[0], p[2],
                sim.d->energy[0], sim.d->energy[1], energy, dissipated,
                energy + dissipated, sim.d->ncon);
            if (i < n) sim.step();
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n'; return 1;
    }
}

#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    int q1=s.qadr("shoulder"),q2=s.qadr("elbow"),v1=s.vadr("shoulder"),v2=s.vadr("elbow");
    s.d->qpos[q1]=.8; s.d->qpos[q2]=-.5;
    telemetry("time,q1,q2,v1,v2,potential,kinetic,energy,tip_x,tip_z");
    for(int i=0;i<steps(s,10);++i){s.forward(); mj_energyPos(s.m,s.d); mj_energyVel(s.m,s.d);
        const auto* p=s.d->site_xpos+3*s.site("tip");
        row(s.d->time,s.d->qpos[q1],s.d->qpos[q2],s.d->qvel[v1],s.d->qvel[v2],s.d->energy[0],s.d->energy[1],s.d->energy[0]+s.d->energy[1],p[0],p[2]);s.step();}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

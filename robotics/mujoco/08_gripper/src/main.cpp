#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    Joint finger(s,"finger"); const int adr=s.m->sensor_adr[s.sensor("touch")];
    telemetry("time,position,velocity,target_force,contact_force,force_error,command,contacts");
    double command=0;
    for(int i=0;i<steps(s,5);++i){s.forward();double t=s.d->time,f=s.d->sensordata[adr],ref=4.,e=ref-f;
        // Approach gently until contact, then incremental force feedback; a velocity term damps approach.
        if(f<.05 && s.d->qpos[finger.q]<.165) command=std::clamp(1.5-4*s.d->qvel[finger.v],0.,3.);
        else command=std::clamp(command+8*e*s.m->opt.timestep,0.,10.);
        s.d->ctrl[finger.a]=command;
        row(t,s.d->qpos[finger.q],s.d->qvel[finger.v],ref,f,e,command,s.d->ncon);s.step();}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

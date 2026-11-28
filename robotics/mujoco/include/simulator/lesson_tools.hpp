#pragma once
#include "helpers.hpp"
#include <array>
#include <cmath>
#include <vector>
namespace simulator {
inline int steps(const Simulator& s,double duration) {return static_cast<int>(std::llround(duration/s.m->opt.timestep));}
inline void telemetry(const char* header) {std::cout<<std::fixed<<std::setprecision(12)<<header<<'\n';}
template<class... T> void row(T... x) {int i=0; ((std::cout<<(i++?",":"")<<x),...);std::cout<<'\n';}
struct Joint {
    int q,v,a;
    Joint(const Simulator& s,const std::string& name):q(s.qadr(name.c_str())),v(s.vadr(name.c_str())),a(s.motor((name+"_motor").c_str())){}
    double control(Simulator& s,double target,double speed,double kp,double kd,bool bias=true) const {
        double u=kp*(target-s.d->qpos[q])+kd*(speed-s.d->qvel[v])+(bias?s.d->qfrc_bias[v]:0);
        return s.d->ctrl[a]=std::clamp(u,(double)s.m->actuator_ctrlrange[2*a],(double)s.m->actuator_ctrlrange[2*a+1]);
    }
};
inline double norm2(double x,double y){return std::hypot(x,y);}
}

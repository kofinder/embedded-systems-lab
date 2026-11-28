#pragma once
#include "helpers.hpp"
#include <telemetry/CsvWriter.hpp>
#include <array>
#include <cmath>
#include <vector>
namespace simulator {
inline int steps(const Simulator& s,double duration) {return static_cast<int>(std::llround(duration/s.m->opt.timestep));}
// Compatibility helpers for existing lessons; implementation is engine-independent.
inline void telemetry(const char* header) { robotics::telemetry::write_header(std::cout, header); }
template<class... T> void row(T... x) { robotics::telemetry::write_row(std::cout, x...); }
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

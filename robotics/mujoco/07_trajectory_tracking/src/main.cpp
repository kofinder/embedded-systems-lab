#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    Joint a(s,"shoulder"),b(s,"elbow");
    telemetry("time,target1,position1,velocity1,error1,torque1,target2,position2,velocity2,error2,torque2");
    for(int i=0;i<steps(s,8);++i){s.forward();double t=s.d->time;
        // Smooth quintic point-to-point move in 2 s, then hold.
        double z=std::clamp(t/2.,0.,1.),h=z*z*z*(10+z*(-15+6*z)),hd=30*z*z*(1-z)*(1-z)/2.;
        double r1=.9*h,r2=-.7*h,u1=a.control(s,r1,.9*hd,35,5),u2=b.control(s,r2,-.7*hd,25,3);
        row(t,r1,s.d->qpos[a.q],s.d->qvel[a.v],r1-s.d->qpos[a.q],u1,r2,s.d->qpos[b.q],s.d->qvel[b.v],r2-s.d->qpos[b.q],u2);s.step();}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

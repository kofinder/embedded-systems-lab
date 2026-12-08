#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    Joint a(s,"shoulder"),b(s,"elbow"); const int tip=s.site("tip");
    telemetry("time,q1,q2,tip_x,tip_y,tip_z,analytic_x,analytic_y,fk_error");
    // A kinematic sweep, not time-integrated physics. The time column is a sweep parameter in seconds.
    for(int i=0;i<=400;++i){double t=i*.01,q1=.9*std::sin(t),q2=.8*std::cos(t);
        s.d->qpos[a.q]=q1;s.d->qpos[b.q]=q2;s.forward();const auto* p=s.d->site_xpos+3*tip;
        double x=.4*std::cos(q1)+.3*std::cos(q1+q2),y=.4*std::sin(q1)+.3*std::sin(q1+q2);
        row(t,q1,q2,p[0],p[1],p[2],x,y,norm2(x-p[0],y-p[1]));}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

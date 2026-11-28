#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    int x=s.qadr("x"),y=s.qadr("y"),yaw=s.qadr("yaw"),l=s.qadr("left_wheel"),r=s.qadr("right_wheel");
    const double radius=.06,track=.32,dt=.01,wl=3.,wr=5.; double v=radius*(wr+wl)/2,omega=radius*(wr-wl)/track;
    telemetry("time,x,y,yaw,left_speed,right_speed,linear_speed,yaw_rate,analytic_x,analytic_y,xy_error");
    for(int i=0;i<=1000;++i){double t=i*dt; s.forward();double ax=v/omega*std::sin(omega*t),ay=v/omega*(1-std::cos(omega*t));
        row(t,s.d->qpos[x],s.d->qpos[y],s.d->qpos[yaw],wl,wr,v,omega,ax,ay,norm2(ax-s.d->qpos[x],ay-s.d->qpos[y]));
        double th=s.d->qpos[yaw]; // exact constant-wheel-speed integration
        s.d->qpos[x]+=v/omega*(std::sin(th+omega*dt)-std::sin(th));
        s.d->qpos[y]+=v/omega*(std::cos(th)-std::cos(th+omega*dt));
        s.d->qpos[yaw]+=omega*dt;s.d->qpos[l]+=wl*dt;s.d->qpos[r]+=wr*dt;}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

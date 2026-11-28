#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    Joint cart(s,"cart"); constexpr int H=5,options=5,substeps=10;constexpr double dt=.05,target=1.;const double values[options]={-4,-2,0,2,4};
    if(std::abs(s.m->opt.timestep*substeps-dt)>1e-9)throw std::runtime_error("MPC expects physics dt=.005");
    telemetry("time,target,position,velocity,error,force,predicted_cost");
    double u=0,best=0;int count=1;for(int j=0;j<H;++j)count*=options;
    for(int i=0;i<steps(s,8);++i){double x=s.d->qpos[cart.q],v=s.d->qvel[cart.v];
        if(i%substeps==0){best=1e100;for(int k=0;k<count;++k){int code=k;double px=x,pv=v,cost=0,first=0;
            for(int h=0;h<H;++h){double f=values[code%options];code/=options;if(h==0)first=f;
                // Match implicitfast integration of the ideal unit-mass slide over 10 substeps.
                for(int j=0;j<substeps;++j){pv+=f*s.m->opt.timestep;px+=pv*s.m->opt.timestep;}
                cost+=20*(px-target)*(px-target)+2*pv*pv+.03*f*f;}
            cost+=120*(px-target)*(px-target)+10*pv*pv;
            if(cost<best){best=cost;u=first;}}}
        s.d->ctrl[cart.a]=u;row(s.d->time,target,x,v,target-x,u,best);s.step();}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

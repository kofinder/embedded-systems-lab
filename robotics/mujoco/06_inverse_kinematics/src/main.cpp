#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    Joint a(s,"shoulder"),b(s,"elbow"); const int tip=s.site("tip");
    s.d->qpos[a.q]=.3;s.d->qpos[b.q]=.6;
    std::vector<mjtNum> j(3*s.m->nv); const int n=s.m->nv; const double tx=.35,ty=.35,lambda=.04;
    telemetry("time,iteration,target_x,target_y,tip_x,tip_y,ik_error,q1,q2");
    for(int i=0;i<=150;++i){s.forward();const auto* p=s.d->site_xpos+3*tip;
        double ex=tx-p[0],ey=ty-p[1];row(i*.01,i,tx,ty,p[0],p[1],norm2(ex,ey),s.d->qpos[a.q],s.d->qpos[b.q]);
        mj_jacSite(s.m,s.d,j.data(),nullptr,tip);
        double x1=j[a.v],x2=j[b.v],y1=j[n+a.v],y2=j[n+b.v];
        double A=x1*x1+x2*x2+lambda*lambda,B=x1*y1+x2*y2,C=y1*y1+y2*y2+lambda*lambda;
        double det=A*C-B*B, ux=(C*ex-B*ey)/det,uy=(A*ey-B*ex)/det;
        s.d->qpos[a.q]=std::clamp(s.d->qpos[a.q]+std::clamp(.6*(x1*ux+y1*uy),-.15,.15),-2.8,2.8);
        s.d->qpos[b.q]=std::clamp(s.d->qpos[b.q]+std::clamp(.6*(x2*ux+y2*uy),-.15,.15),-2.8,2.8);}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    std::vector<Joint> joints;for(auto n:{"waist","left_shoulder","left_elbow","left_hip","left_knee","right_shoulder","right_elbow","right_hip","right_knee"})joints.emplace_back(s,n);
    int hand=s.site("left_hand"),n=s.m->nv;std::vector<mjtNum> jac(3*n);const double tx=.16,tz=.87;
    telemetry("time,hand_x,hand_z,target_x,target_z,hand_error,waist,waist_error,max_torque");
    for(int i=0;i<steps(s,6);++i){s.forward();const auto* p=s.d->site_xpos+3*hand;double ex=tx-p[0],ez=tz-p[2];mj_jacSite(s.m,s.d,jac.data(),nullptr,hand);
        double vx=0,vz=0;for(int j=0;j<n;++j){vx+=jac[j]*s.d->qvel[j];vz+=jac[2*n+j]*s.d->qvel[j];}
        double fx=55*ex-8*vx,fz=55*ez-8*vz,maxu=0;
        for(size_t j=0;j<joints.size();++j){const auto& a=joints[j];double ref=(j==2||j==6)?-.35:((j==4||j==8)?-.2:0.);
            double u=12*(ref-s.d->qpos[a.q])-2*s.d->qvel[a.v]+s.d->qfrc_bias[a.v]+jac[a.v]*fx+jac[2*n+a.v]*fz;
            u=std::clamp(u,(double)s.m->actuator_ctrlrange[2*a.a],(double)s.m->actuator_ctrlrange[2*a.a+1]);s.d->ctrl[a.a]=u;maxu=std::max(maxu,std::abs(u));}
        row(s.d->time,p[0],p[2],tx,tz,norm2(ex,ez),s.d->qpos[joints[0].q],-s.d->qpos[joints[0].q],maxu);s.step();}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

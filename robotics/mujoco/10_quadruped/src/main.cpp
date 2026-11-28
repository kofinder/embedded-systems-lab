#include <simulator/lesson_tools.hpp>
using namespace simulator;
int main(int argc, char** argv) { try {
    Simulator s{path_from_args(argc, argv)};

    std::vector<Joint> hip,knee;for(auto name:{"fl","fr","rl","rr"}){hip.emplace_back(s,std::string(name)+"_hip");knee.emplace_back(s,std::string(name)+"_knee");}
    int torso=s.body("torso");const std::string mode=argc>2?argv[2]:"stand";if(mode!="stand"&&mode!="trot")throw std::runtime_error("Use stand or trot");
    for(int j=0;j<4;++j){s.d->qpos[hip[j].q]=.25;s.d->qpos[knee[j].q]=-.5;}
    telemetry("time,base_x,base_y,base_z,fallen,contacts,fl_hip_target,fl_hip,fl_knee_target,fl_knee,max_command");
    for(int i=0;i<steps(s,5);++i){s.forward();double t=s.d->time,maxu=0,rh=0,rk=0;const auto* p=s.d->xpos+3*torso;
        for(int j=0;j<4;++j){double ph=2*3.141592653589793*1.5*t+((j==1||j==2)?3.141592653589793:0),amp=mode=="trot"?.16*std::min(t,1.):0.;
            double h=.25+amp*std::sin(ph),k=-.5-amp*std::max(0.,std::cos(ph));
            maxu=std::max(maxu,std::abs(hip[j].control(s,h,0,38,2)));maxu=std::max(maxu,std::abs(knee[j].control(s,k,0,32,2)));if(j==0){rh=h;rk=k;}}
        bool fallen=p[2]<.18;row(t,p[0],p[1],p[2],int(fallen),s.d->ncon,rh,s.d->qpos[hip[0].q],rk,s.d->qpos[knee[0].q],maxu);if(fallen)break;s.step();}

    return 0;
} catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; } }

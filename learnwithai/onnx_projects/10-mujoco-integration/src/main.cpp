#include "lab.hpp"
#include <mujoco/mujoco.h>
#include <fstream>
#include <memory>
int main(int argc,char** argv) try {
    lab::Model policy(argc>1?argv[1]:"models/pd.onnx");char error[1024]{};
    std::unique_ptr<mjModel,decltype(&mj_deleteModel)> m(mj_loadXML(argc>2?argv[2]:"assets/slider.xml",nullptr,error,sizeof(error)),mj_deleteModel);
    lab::require(bool(m),std::string("MuJoCo load: ")+error);
    std::unique_ptr<mjData,decltype(&mj_deleteData)> d(mj_makeData(m.get()),mj_deleteData);
    lab::require(bool(d) && m->nq==1&&m->nv==1&&m->nu==1,"Expected one-axis model");
    d->qpos[0]=0.8;mj_forward(m.get(),d.get());
    std::ofstream csv("trajectory.csv");lab::require(bool(csv),"Cannot open CSV");csv<<"time,position,velocity,control\n";
    // Physics 500 Hz, policy 50 Hz. Hold last control for 10 physics steps.
    for(int step=0;step<2500;++step){
        if(step%10==0){std::vector<float> obs{static_cast<float>(d->qpos[0]),static_cast<float>(d->qvel[0])};
            auto out=policy.run(obs,{1,2});float action=out.data.at(0);lab::require(std::isfinite(action),"Bad policy action");
            d->ctrl[0]=std::clamp(static_cast<double>(action),-1.0,1.0);
            csv<<d->time<<','<<d->qpos[0]<<','<<d->qvel[0]<<','<<d->ctrl[0]<<'\n';}
        mj_step(m.get(),d.get());
    }
    lab::require(std::isfinite(d->qpos[0])&&std::abs(d->qpos[0])<.05,"Slider did not settle");
    lab::require(std::abs(d->qvel[0])<.05,"Slider velocity did not settle");
    std::cout<<"MuJoCo version: "<<mj_versionString()<<" final position: "<<d->qpos[0]<<"\nPASS: trajectory.csv\n";return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

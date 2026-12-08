#include "policy.hpp"
#include <mujoco/mujoco.h>
#include <onnxruntime_cxx_api.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <memory>
#include <cstdlib>
#include <chrono>
#include <vector>
int main(int argc,char** argv) try {
 if(argc!=2) throw std::runtime_error("Supply ONNX path");
 namespace fs=std::filesystem; auto root=fs::absolute(argv[1]).parent_path().parent_path();
 char error[1024]{}; auto xml=root/"data/robot.xml";
 std::unique_ptr<mjModel,decltype(&mj_deleteModel)> m(mj_loadXML(xml.c_str(),nullptr,error,sizeof(error)),mj_deleteModel);
 if(!m) throw std::runtime_error(error);
 std::unique_ptr<mjData,decltype(&mj_deleteData)> d(mj_makeData(m.get()),mj_deleteData);
 if(!d||m->nq!=1||m->nv!=1||m->nu!=1) throw std::runtime_error("Invalid simulation interface");
 Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"mujoco"); Ort::SessionOptions opts; opts.SetIntraOpNumThreads(1); Ort::Session session(env,argv[1],opts);
 auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
 std::array<int64_t,2> shape{1,3}; const char* in[]={"observation"};const char* out[]={"action"};
 double target=std::getenv("SIM_TARGET")?std::stod(std::getenv("SIM_TARGET")):0.7; observation(0,0,target);
 auto dir=root/"build/simulation_artifacts";fs::create_directories(dir);std::ofstream csv(dir/"cpp.csv");if(!csv)throw std::runtime_error("Cannot open trace");csv<<std::setprecision(17)<<"time,q,v,target,action\n";
 std::vector<double> lat;
 for(int i=0;i<300;++i){auto x=observation(d->qpos[0],d->qvel[0],target);auto tensor=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),shape.data(),shape.size());
 auto t=std::chrono::steady_clock::now();auto y=session.Run(Ort::RunOptions{nullptr},in,&tensor,1,out,1);if(i>=10)lat.push_back(std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t).count());
 auto info=y[0].GetTensorTypeAndShapeInfo();if(info.GetShape()!=std::vector<int64_t>{1,1}||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Invalid output interface");
 float raw=y[0].GetTensorData<float>()[0],a=validate_action(raw);if(std::abs(raw-reference(x))>1e-5+1e-5*std::abs(reference(x)))throw std::runtime_error("Policy parity failed");
 csv<<d->time<<','<<d->qpos[0]<<','<<d->qvel[0]<<','<<target<<','<<a<<'\n';d->ctrl[0]=a;for(int j=0;j<5;++j)mj_step(m.get(),d.get());}
 observation(d->qpos[0],d->qvel[0],target);std::sort(lat.begin(),lat.end());std::cout<<"final q "<<d->qpos[0]<<" target "<<target<<" sim time "<<d->time<<" median inference ms "<<(lat[144]+lat[145])/2<<'\n';if(std::abs(d->qpos[0]-target)>0.03)throw std::runtime_error("Tracking acceptance failed");return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

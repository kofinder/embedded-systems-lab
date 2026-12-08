#include "policy.hpp"
#include <mujoco/mujoco.h>
#include <onnxruntime_cxx_api.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <iomanip>
#include <vector>
int main(int argc,char** argv) try {
 if(argc!=2)throw std::runtime_error("Supply ONNX path");namespace fs=std::filesystem;auto root=fs::absolute(argv[1]).parent_path().parent_path();
 char error[1024]{};std::unique_ptr<mjModel,decltype(&mj_deleteModel)> m(mj_loadXML((root/"data/robot.xml").c_str(),nullptr,error,sizeof(error)),mj_deleteModel);
 if(!m||m->nq!=1||m->nv!=1||m->nu!=1)throw std::runtime_error(error);
 Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"vla");Ort::SessionOptions options;options.SetIntraOpNumThreads(1);Ort::Session session(env,argv[1],options);auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
 std::array<int64_t,3> si{1,2,21};std::array<int64_t,2> sv{1,2};const char* names[]={"image","language","state"};const char* outputs[]={"action"};
 auto dir=root/"build/vla_artifacts";fs::create_directories(dir);
 for(int instruction=0;instruction<2;++instruction){
 std::unique_ptr<mjData,decltype(&mj_deleteData)> d(mj_makeData(m.get()),mj_deleteData);if(!d)throw std::runtime_error("mj_makeData failed");double target=instruction?0.7:-0.7;
 std::ofstream f(dir/(instruction?"cpp_blue.csv":"cpp_red.csv"));if(!f)throw std::runtime_error("trace open failed");f<<std::setprecision(17)<<"time,q,v,target,torque\n";
 for(int i=0;i<300;++i){auto x=observe(3,17,instruction,d->qpos[0],d->qvel[0]);std::array<Ort::Value,3> inputs{
 Ort::Value::CreateTensor<float>(mem,x.image.data(),42,si.data(),3),Ort::Value::CreateTensor<float>(mem,x.language.data(),2,sv.data(),2),Ort::Value::CreateTensor<float>(mem,x.state.data(),2,sv.data(),2)};
 auto y=session.Run(Ort::RunOptions{nullptr},names,inputs.data(),3,outputs,1);auto info=y[0].GetTensorTypeAndShapeInfo();if(info.GetShape()!=std::vector<int64_t>{1,1}||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("output contract");float a=decode(y[0].GetTensorData<float>()[0]);f<<d->time<<','<<d->qpos[0]<<','<<d->qvel[0]<<','<<target<<','<<a<<'\n';d->ctrl[0]=a;for(int j=0;j<5;++j)mj_step(m.get(),d.get());}
 std::cout<<"final "<<d->qpos[0]<<" target "<<target<<'\n';if(!std::isfinite(d->qpos[0])||std::abs(d->qpos[0]-target)>.03)throw std::runtime_error("tracking failed");}
 return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

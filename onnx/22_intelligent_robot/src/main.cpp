#include "capstone.hpp"
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <memory>
#ifndef REFERENCE_ONLY
#include <mujoco/mujoco.h>
#include <onnxruntime_cxx_api.h>
struct Plant {
 mjModel* m;std::unique_ptr<mjData,decltype(&mj_deleteData)> d;double q=0,v=0,time=0;
 explicit Plant(mjModel* model):m(model),d(mj_makeData(m),mj_deleteData){if(!d)throw std::runtime_error("mj_makeData failed");}
 void step(double a){d->ctrl[0]=a;for(int i=0;i<5;++i)mj_step(m,d.get());q=d->qpos[0];v=d->qvel[0];time=d->time;}
 void stop(){d->ctrl[0]=0;}
};
#endif
namespace fs=std::filesystem;
template<class Factory,class Predict> int run(const fs::path& dir,Factory factory,Predict predict){fs::create_directories(dir);std::ofstream summary(dir/"cpp_summary.csv");if(!summary)throw std::runtime_error("summary open failed");summary<<std::setprecision(17)<<"task,status,final_q,final_v,steps\n";bool ok=true;for(auto& t:tasks){auto p=factory();auto result=episode(t,p,predict);std::ofstream f(dir/(std::string("cpp_")+t.name+".csv"));if(!f)throw std::runtime_error("trace open failed");f<<std::setprecision(17)<<"time,q,v,target,torque\n";for(auto& row:result.rows){for(int i=0;i<5;++i)f<<row[i]<<(i==4?'\n':',');}summary<<t.name<<','<<result.status<<','<<p.q<<','<<p.v<<','<<result.rows.size()<<'\n';std::cout<<t.name<<' '<<result.status<<' '<<p.q<<' '<<result.rows.size()<<'\n';ok &= result.status==t.expected;}return ok?0:1;}
int main(int argc,char** argv) try{
#ifdef REFERENCE_ONLY
 if(argc!=2){throw std::runtime_error("supply project root");}
 return run(fs::path(argv[1])/"build/capstone_artifacts/reference",[]{return ReferencePlant{};},expert);
#else
 if(argc!=2){throw std::runtime_error("supply ONNX path");}
 auto root=fs::absolute(argv[1]).parent_path().parent_path();char error[1024]{};std::unique_ptr<mjModel,decltype(&mj_deleteModel)> m(mj_loadXML((root/"data/robot.xml").c_str(),nullptr,error,sizeof(error)),mj_deleteModel);if(!m)throw std::runtime_error(error);if(m->nq!=1||m->nv!=1||m->nu!=1||std::abs(m->opt.timestep-.002)>1e-10)throw std::runtime_error("physics contract");
 Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"capstone");Ort::SessionOptions options;options.SetIntraOpNumThreads(1);Ort::Session s(env,argv[1],options);auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);std::array<int64_t,3> si{1,2,21};std::array<int64_t,2> sv{1,2};const char* names[]={"image","language","state"};const char* outs[]={"action"};
 auto predict=[&](Observation x){std::array<Ort::Value,3> inputs{Ort::Value::CreateTensor<float>(mem,x.image.data(),42,si.data(),3),Ort::Value::CreateTensor<float>(mem,x.language.data(),2,sv.data(),2),Ort::Value::CreateTensor<float>(mem,x.state.data(),2,sv.data(),2)};auto y=s.Run(Ort::RunOptions{nullptr},names,inputs.data(),3,outs,1);auto info=y[0].GetTensorTypeAndShapeInfo();if(info.GetShape()!=std::vector<int64_t>{1,1}||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("output contract");return y[0].GetTensorData<float>()[0];};
 return run(root/"build/capstone_artifacts/mujoco",[&]{return Plant(m.get());},predict);
#endif
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

#include <onnxruntime_cxx_api.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>
namespace fs=std::filesystem;
std::vector<float> read(const fs::path& p,size_t n){std::ifstream f(p);std::vector<float> v;float x;while(f>>x)v.push_back(x);if(v.size()!=n||!f.eof())throw std::runtime_error("bad fixture: "+p.string());return v;}
int main(int argc,char** argv){try{
 if(argc!=2)throw std::runtime_error("expected model path");
 auto dir=fs::path(argv[1]).parent_path();auto x=read(dir/"eval_input.txt",32*256);auto ref=read(dir/"eval_reference.txt",32*64);
 Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"quantization");auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
 const char* ins[]={"X"};const char* outs[]={"Y"};
 for(const std::string name:{"quantization","dynamic_int8","static_qdq","static_qoperator"}){
  Ort::SessionOptions opts;opts.SetIntraOpNumThreads(1);opts.SetGraphOptimizationLevel(ORT_ENABLE_ALL);
  auto p=dir/(name+".onnx");Ort::Session s(env,p.c_str(),opts);
  for(int64_t batch:{1,32}){
   int64_t shape[]={batch,256};auto input=Ort::Value::CreateTensor<float>(mem,x.data(),batch*256,shape,2);
   auto run=[&](){return s.Run(Ort::RunOptions{nullptr},ins,&input,1,outs,1);};
   auto result=run();auto info=result[0].GetTensorTypeAndShapeInfo();
   if(info.GetShape()!=std::vector<int64_t>{batch,64}||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("bad output interface");
   const float* y=result[0].GetTensorData<float>();double se=0,ss=0,ma=0;
   for(int64_t i=0;i<batch*64;i++){if(!std::isfinite(y[i]))throw std::runtime_error("nonfinite output");double e=double(y[i])-ref[i];se+=e*e;ss+=double(ref[i])*ref[i];ma=std::max(ma,std::abs(e));if(name=="quantization"&&std::abs(e)>1e-5+1e-5*std::abs(ref[i]))throw std::runtime_error("FP32 parity failed");}
   double nr=std::sqrt(se/std::max(ss,1e-24));if(name!="quantization"&&nr>0.1)throw std::runtime_error("error budget exceeded");
   if(batch==32){std::ofstream f(dir/(name+"_cpp.txt"));f<<std::setprecision(9);for(int i=0;i<32*64;i++)f<<y[i]<<'\n';if(!f)throw std::runtime_error("write failed");}
   for(int i=0;i<20;i++)run();std::vector<double> ts;for(int i=0;i<200;i++){auto t=std::chrono::steady_clock::now();run();ts.push_back(std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t).count());}std::sort(ts.begin(),ts.end());
   std::cout<<name<<" batch="<<batch<<" bytes="<<fs::file_size(p)<<" nrmse="<<nr<<" max_abs="<<ma<<" p50_ms="<<(ts[99]+ts[100])/2<<" p95_ms="<<ts[189]<<'\n';
  }
 }
 return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}

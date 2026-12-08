#ifndef REFERENCE_ONLY
#include <onnxruntime_cxx_api.h>
#endif
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using Data=std::vector<float>;
constexpr int D=512;
Data sample(int n){Data x(n*D); for(size_t i=0;i<x.size();++i)x[i]=(int(i%23)-11)/16.f;return x;}
Data reference(const Data& x){Data y(x.size());for(size_t b=0;b<x.size()/D;++b)for(int j=0;j<D;++j){float sum=0;for(int i=0;i<D;++i)sum+=x[b*D+i]*((i*7+j*3)%17-8)/128.f;y[b*D+j]=std::max(0.f,sum);}return y;}
#ifndef REFERENCE_ONLY
using Clock=std::chrono::steady_clock;
double ms(Clock::time_point t){return std::chrono::duration<double,std::milli>(Clock::now()-t).count();}
void check(const Ort::Value& y,const Data& ref,int n){auto info=y.GetTensorTypeAndShapeInfo();if(info.GetShape()!=std::vector<int64_t>{n,D} || info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("output contract");auto p=y.GetTensorData<float>();for(size_t i=0;i<ref.size();++i)if(!std::isfinite(p[i])||std::abs(p[i]-ref[i])>1e-4+1e-4*std::abs(ref[i]))throw std::runtime_error("parity failure");}
#endif
int main(int argc,char** argv){try{
#ifdef REFERENCE_ONLY
(void)argc;(void)argv;for(int n:{1,32,128}){auto y=reference(sample(n));std::cout<<n<<' '<<std::accumulate(y.begin(),y.end(),0.0)<<'\n';}
#else
if(argc!=2)throw std::runtime_error("model path required");
auto path=std::filesystem::absolute(argv[1]);auto out=path.parent_path().parent_path()/"build/acceleration_artifacts";std::filesystem::create_directories(out);
std::string mode=std::getenv("ACCEL_EP")?std::getenv("ACCEL_EP"):"cpu";if(mode!="cpu"&&mode!="cuda")throw std::runtime_error("Native lab supports cpu/cuda only; use Python for other EPs");
int device=std::getenv("ACCEL_DEVICE")?std::stoi(std::getenv("ACCEL_DEVICE")):0;
auto available=Ort::GetAvailableProviders();for(auto& p:available)std::cout<<p<<'\n';
Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"AccelerationLab");
auto options=[&](bool profile){Ort::SessionOptions o;o.SetIntraOpNumThreads(1);o.SetGraphOptimizationLevel(ORT_ENABLE_ALL);if(mode=="cuda"){if(std::find(available.begin(),available.end(),"CUDAExecutionProvider")==available.end())throw std::runtime_error("CUDA EP unavailable");OrtCUDAProviderOptions cuda{};cuda.device_id=device;o.AppendExecutionProvider_CUDA(cuda);}if(profile)o.EnableProfiling((out/("cpp_"+mode+"_profile")).c_str());return o;};
auto opts=options(false);auto t=Clock::now();Ort::Session s(env,path.c_str(),opts);std::cout<<"session_ms="<<ms(t)<<'\n';
auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);const char* in[]={"X"};const char* outputs[]={"Y"};
std::ofstream csv(out/("cpp_"+mode+".csv"));if(!csv)throw std::runtime_error("cannot write report");csv<<"batch,p50_ms,p95_ms,samples_per_s\n";
for(int n:{1,32,128}){auto x=sample(n),ref=reference(x);int64_t dims[]={n,D};auto tensor=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),dims,2);auto run=[&](){return s.Run(Ort::RunOptions{nullptr},in,&tensor,1,outputs,1);};auto y=run();check(y[0],ref,n);for(int i=0;i<10;++i)run();std::vector<double> times;for(int i=0;i<50;++i){t=Clock::now();auto result=run();times.push_back(ms(t));}std::sort(times.begin(),times.end());double mean=std::accumulate(times.begin(),times.end(),0.0)/times.size();auto pct=[&](double p){double k=p*(times.size()-1);size_t i=size_t(k);return times[i]+(k-i)*(times[std::min(i+1,times.size()-1)]-times[i]);};csv<<n<<','<<pct(.5)<<','<<pct(.95)<<','<<n*1000/mean<<'\n';std::cout<<"batch="<<n<<" p50_ms="<<pct(.5)<<" p95_ms="<<pct(.95)<<'\n';}
auto po=options(true);Ort::Session ps(env,path.c_str(),po);auto x=sample(32);int64_t dims[]={32,D};auto tx=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),dims,2);auto y=ps.Run(Ort::RunOptions{nullptr},in,&tx,1,outputs,1);check(y[0],reference(x),32);Ort::AllocatorWithDefaultOptions allocator;auto trace=ps.EndProfilingAllocated(allocator);std::cout<<"Profile: "<<trace.get()<<" (inspect provider events with profile_report.py)\n";
#endif
return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}

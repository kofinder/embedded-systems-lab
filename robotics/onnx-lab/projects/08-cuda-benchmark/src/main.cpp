#include "lab.hpp"
#include <chrono>
#include <array>
#include <unordered_map>
using Clock=std::chrono::steady_clock;
std::vector<float> benchmark(Ort::Env& env,const char* path,Ort::SessionOptions& opts,const char* label){
    Ort::Session s(env,path,opts);
    auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
    std::vector<float> x(256*512,0.5f);std::array<int64_t,2> shape{256,512};
    auto t=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),shape.data(),shape.size());
    const char* in[]={"x"};const char* out[]={"y"};
    auto one=[&](){return s.Run(Ort::RunOptions{nullptr},in,&t,1,out,1);};
    for(int i=0;i<5;++i)one();
    std::vector<double> ms;std::vector<float> result;
    for(int i=0;i<30;++i){auto start=Clock::now();auto r=one();auto end=Clock::now();
        ms.push_back(std::chrono::duration<double,std::milli>(end-start).count());
        if(i==29){auto p=r[0].GetTensorData<float>();result.assign(p,p+r[0].GetTensorTypeAndShapeInfo().GetElementCount());}}
    std::sort(ms.begin(),ms.end());double mean=std::accumulate(ms.begin(),ms.end(),0.0)/ms.size();
    lab::require(!result.empty()&&std::all_of(result.begin(),result.end(),[](float v){return std::isfinite(v);}),"Nonfinite output");
    std::cout<<label<<" mean="<<mean<<" ms p50="<<ms[ms.size()/2]<<" ms p95="<<ms[28]<<" ms\n";
    return result;
}
int main(int argc,char** argv) try {
    const char* path=argc>1?argv[1]:"models/benchmark.onnx";
    std::string mode=argc>2?argv[2]:"cpu";
    Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"benchmark");auto cpu=lab::options(1);
    auto reference=benchmark(env,path,cpu,"CPU (1 thread)");
    if(mode=="cpu"){std::cout<<"PASS: CPU only; CUDA not tested\n";return 0;}
    auto gpu=lab::options(1);
    if(mode=="cuda-legacy"){
        OrtCUDAProviderOptions cuda{};cuda.device_id=0;gpu.AppendExecutionProvider_CUDA(cuda);
    }else if(mode=="cuda-plugin"){
        lab::require(argc==4,"Provide absolute CUDA plugin .so path");
        env.RegisterExecutionProviderLibrary("cuda-lab",argv[3]);
        std::vector<Ort::ConstEpDevice> devices;
        for(const auto& d:env.GetEpDevices())if(std::string(d.EpName())=="CUDAExecutionProvider"){devices.push_back(d);break;}
        lab::require(!devices.empty(),"CUDA plugin did not expose a device");
        gpu.AppendExecutionProvider_V2(env,devices,std::unordered_map<std::string,std::string>{});
    }else throw std::runtime_error("Mode must be cpu, cuda-legacy or cuda-plugin");
    // Fail instead of silently running unsupported nodes on CPU.
    gpu.AddConfigEntry("session.disable_cpu_ep_fallback","1");
    auto result=benchmark(env,path,gpu,"CUDA (host I/O)");
    lab::require(reference.size()==result.size(),"Output size mismatch");
    for(size_t i=0;i<result.size();++i)lab::near(result[i],reference[i],.003f);
    std::cout<<"PASS: CUDA output matches CPU\n";return 0;
} catch(const std::exception& e){std::cerr<<"Benchmark failed: "<<e.what()<<'\n';return 1;}

#include "lab.hpp"
#include <array>
int main(int argc,char** argv) try {
    Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"advanced-runtime");
    auto opts=lab::options();opts.EnableProfiling("ort_profile");
    Ort::Session session(env,argc>1?argv[1]:"models/runtime.onnx",opts);
    Ort::AllocatorWithDefaultOptions allocator;
    auto in=session.GetInputNameAllocated(0,allocator),out=session.GetOutputNameAllocated(0,allocator);
    auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
    std::array<float,8> x{1,2,3,4,5,6,7,8},y{};
    std::array<int64_t,2> shape{2,4};
    auto input=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),shape.data(),shape.size());
    auto output=Ort::Value::CreateTensor<float>(mem,y.data(),y.size(),shape.data(),shape.size());
    Ort::IoBinding binding(session);binding.BindInput(in.get(),input);binding.BindOutput(out.get(),output);
    for(int i=0;i<3;++i){
        x[0]=static_cast<float>(i+1);binding.SynchronizeInputs();
        session.Run(Ort::RunOptions{nullptr},binding);binding.SynchronizeOutputs();
        for(size_t j=0;j<x.size();++j)lab::near(y[j],2*x[j]);
        std::cout<<"Run "<<i<<" -> "<<y[0]<<'\n';
    }
    binding.ClearBoundInputs();binding.ClearBoundOutputs();
    auto profile=session.EndProfilingAllocated(allocator);
    std::cout<<"Profile: "<<profile.get()<<"\nPASS\n";return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

// Lesson 09: CPU runtime session, optimization, timing and buffer ownership.
#ifndef REFERENCE_ONLY
#include <onnxruntime_cxx_api.h>
#endif
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using Data = std::vector<float>;
using Shape = std::vector<int64_t>;
using Clock = std::chrono::steady_clock;
static double elapsed(Clock::time_point start) {
    return std::chrono::duration<double, std::milli>(Clock::now()-start).count();
}
static Data sample(int64_t n) {
    Data x(n*3);
    for (int64_t i=0;i<n*3;++i) x[i]=static_cast<float>((i+6)%11-5);
    return x;
}
static Data reference(const Data& x) {
    Data y;
    for (std::size_t i=0;i<x.size();i+=3) {
        y.push_back(std::max(0.0f,x[i]+2*x[i+1]-x[i+2]+0.5f));
        y.push_back(std::max(0.0f,-x[i]+2*x[i+2]-0.5f));
    }
    return y;
}
static void verify(const float* data, const Data& expected) {
    for (std::size_t i=0;i<expected.size();++i)
        if (!std::isfinite(data[i]) || std::abs(data[i]-expected[i])>1e-5f*std::abs(expected[i])+1e-6f)
            throw std::runtime_error("Numerical mismatch");
}
static void stats(std::vector<double> times, int64_t n) {
    const double mean=std::accumulate(times.begin(),times.end(),0.0)/times.size();
    std::sort(times.begin(),times.end());
    auto percentile=[&](double p) {
        double index=p*(times.size()-1); auto i=static_cast<std::size_t>(index);
        return times[i]+(index-i)*(times[std::min(i+1,times.size()-1)]-times[i]);
    };
    std::cout << "mean_ms=" << mean << " p50_ms=" << percentile(0.5)
              << " p95_ms=" << percentile(0.95) << " samples/s=" << n*1000/mean << '\n';
}
#ifndef REFERENCE_ONLY
static void check_tensor(const Ort::Value& value, int64_t n, const Data& expected) {
    if (!value.IsTensor()) throw std::runtime_error("Expected tensor");
    auto info=value.GetTensorTypeAndShapeInfo();
    if (info.GetShape()!=Shape{n,2} || info.GetElementCount()!=expected.size() ||
        info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
        throw std::runtime_error("Output shape/type mismatch");
    verify(value.GetTensorData<float>(),expected);
}
static Ort::SessionOptions options(GraphOptimizationLevel level,int threads) {
    Ort::SessionOptions opts;
    opts.SetGraphOptimizationLevel(level);
    opts.SetIntraOpNumThreads(threads);
    opts.SetExecutionMode(ORT_SEQUENTIAL);
    opts.EnableCpuMemArena();
    opts.EnableMemPattern();
    return opts;
}
#endif
int main(int argc,char** argv) {
    try {
#ifdef REFERENCE_ONLY
        (void)argc; (void)argv;
        for(int64_t n:{1,256}) {
            auto y=reference(sample(n));
            std::cout << n << ':';
            for(float v:y) std::cout << ' ' << v;
            std::cout << '\n';
        }
#else
        const auto path=std::filesystem::absolute(argc>1?argv[1]:"model/runtime.onnx");
        const auto artifacts=path.parent_path().parent_path()/"build/runtime_artifacts";
        std::filesystem::create_directories(artifacts);
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"RuntimeLab");
        std::cout << "Available providers:";
        for(const auto& ep:Ort::GetAvailableProviders()) std::cout << ' ' << ep;
        std::cout << '\n' << std::fixed << std::setprecision(6);
        struct Config {const char* name; GraphOptimizationLevel level; int threads;};
        const Config configs[]={{"disabled_t1",ORT_DISABLE_ALL,1},{"basic_t1",ORT_ENABLE_BASIC,1},
                                {"all_t1",ORT_ENABLE_ALL,1},{"all_t2",ORT_ENABLE_ALL,2}};
        auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
        const char* inputs[]={"X"}; const char* outputs[]={"Y"};
        constexpr int warmup=20, runs=200;
        for(const auto& config:configs) {
            auto opts=options(config.level,config.threads);
            auto begin=Clock::now();
            // No accelerator EP appended: use the standard CPU provider.
            Ort::Session session(env,path.c_str(),opts);
            std::cout << '\n' << config.name << " session creation ms=" << elapsed(begin) << '\n';
            for(int64_t n:{1,256}) {
                auto x=sample(n); auto expected=reference(x);
                Shape xs{n,3},ys{n,2};
                auto input=Ort::Value::CreateTensor<float>(memory,x.data(),x.size(),xs.data(),xs.size());
                Ort::RunOptions run_options{nullptr};
                auto run=[&](){return session.Run(run_options,inputs,&input,1,outputs,1);};
                begin=Clock::now(); auto first=run(); auto first_ms=elapsed(begin);
                check_tensor(first.at(0),n,expected);
                std::cout << "batch=" << n << " first shape ms=" << first_ms << '\n';
                for(int i=0;i<warmup;++i) run();
                std::vector<double> times; times.reserve(runs);
                for(int i=0;i<runs;++i) {begin=Clock::now(); auto result=run(); times.push_back(elapsed(begin)); if(i==runs-1) check_tensor(result.at(0),n,expected);}
                std::cout << "Run: "; stats(times,n);
                Data y(n*2); // caller owns this buffer until after the binding is destroyed
                auto output=Ort::Value::CreateTensor<float>(memory,y.data(),y.size(),ys.data(),ys.size());
                Ort::IoBinding binding(session);
                binding.BindInput("X",input); binding.BindOutput("Y",output);
                session.Run(run_options,binding); verify(y.data(),expected);
                for(int i=0;i<warmup;++i) session.Run(run_options,binding);
                times.clear();
                for(int i=0;i<runs;++i) {begin=Clock::now(); session.Run(run_options,binding); times.push_back(elapsed(begin));}
                verify(y.data(),expected);
                std::cout << "IOBinding: "; stats(times,n);
            }
        }
        auto opts=options(ORT_ENABLE_ALL,1);
        auto prefix=artifacts/"cpp_profile";
        opts.EnableProfiling(prefix.c_str());
        Ort::Session session(env,path.c_str(),opts);
        auto x=sample(256); Shape xs{256,3};
        auto input=Ort::Value::CreateTensor<float>(memory,x.data(),x.size(),xs.data(),xs.size());
        for(int i=0;i<5;++i) {
            auto result=session.Run(Ort::RunOptions{nullptr},inputs,&input,1,outputs,1);
            check_tensor(result.at(0),256,reference(x));
        }
        Ort::AllocatorWithDefaultOptions allocator;
        auto profile=session.EndProfilingAllocated(allocator);
        std::cout << "Profile: " << profile.get() << '\n';
        std::cout << "Runtime verification: PASSED\n";
#endif
        return 0;
    } catch(const std::exception& e) {std::cerr << "Runtime lab failed: " << e.what() << '\n'; return 1;}
}

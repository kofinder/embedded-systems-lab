// Lesson 11: simulated sensor replay, inference and application validation.
#ifndef REFERENCE_ONLY
#include <onnxruntime_cxx_api.h>
#endif
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
namespace fs = std::filesystem;
using Clock = std::chrono::steady_clock;
using Features = std::array<float, 3>;
using Scores = std::array<float, 2>;
struct Frame { int id; std::array<double,3> actual, target; };
struct Result { int id; std::string status; float score=0, peak=0; double inference_ms=0, pipeline_ms=0; };

static std::vector<Frame> load_frames(const fs::path& path) {
    std::ifstream in(path);
    std::string line;
    if (!std::getline(in,line)) throw std::runtime_error("Missing sensor CSV");
    if (!line.empty() && line.back()=='\r') line.pop_back();
    if (line!="frame,actual_j1_deg,actual_j2_deg,actual_j3_deg,target_j1_deg,target_j2_deg,target_j3_deg")
        throw std::runtime_error("Unexpected CSV header / joint order");
    std::vector<Frame> frames;
    while (std::getline(in,line)) {
        if (!line.empty() && line.back()=='\r') line.pop_back();
        std::istringstream row(line); std::string field; std::vector<std::string> fields;
        while (std::getline(row,field,',')) fields.push_back(field);
        if (fields.size()!=7 || line.back()==',') throw std::runtime_error("Malformed sensor row");
        std::size_t used=0;
        Frame f{}; f.id=std::stoi(fields[0], &used);
        if (used!=fields[0].size()) throw std::runtime_error("Invalid frame id");
        for (int i=0;i<6;++i) {
            double v=std::stod(fields[i+1], &used);
            if (used!=fields[i+1].size()) throw std::runtime_error("Invalid measurement field");
            if (i<3) f.actual[i]=v; else f.target[i-3]=v;
        }
        frames.push_back(f);
    }
    if (frames.empty()) throw std::runtime_error("No frames");
    return frames;
}
static bool preprocess(const Frame& f, Features& x) {
    for (std::size_t i=0;i<3;++i) {
        if (!std::isfinite(f.actual[i]) || !std::isfinite(f.target[i]) ||
            std::abs(f.actual[i])>180 || std::abs(f.target[i])>180) return false;
        x[i]=static_cast<float>((f.actual[i]-f.target[i])/10.0);
    }
    return true;
}
static Scores reference(const Features& x) {
    float a=std::abs(x[0]), b=std::abs(x[1]), c=std::abs(x[2]);
    return {0.25f*a+0.5f*b+0.25f*c, std::max({a,b,c})};
}
static std::string postprocess(const Scores& y) {
    if (!std::isfinite(y[0]) || !std::isfinite(y[1]) || y[0]<0 || y[0]>y[1]+1e-5f || y[1]<0 || y[1]>36+1e-5f)
        throw std::runtime_error("Output outside diagnostic contract");
    return y[1]>=1.0f?"WARNING":"NOMINAL";
}
static double ms(Clock::time_point a, Clock::time_point b) {
    return std::chrono::duration<double,std::milli>(b-a).count();
}
#ifndef REFERENCE_ONLY
class Runner {
    Ort::Env env{ORT_LOGGING_LEVEL_WARNING,"IntegrationsLab"};
    Ort::SessionOptions options;
    Ort::Session session{nullptr};
    Ort::MemoryInfo memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
public:
    explicit Runner(const fs::path& path) {
        options.SetIntraOpNumThreads(1);
        options.SetGraphOptimizationLevel(ORT_ENABLE_ALL);
        session=Ort::Session(env,path.c_str(),options);
        Ort::AllocatorWithDefaultOptions alloc;
        auto meta=session.GetModelMetadata();
        auto contract=meta.LookupCustomMetadataMapAllocated("lab.contract",alloc);
        if (!contract || std::string(contract.get())!="joint-error-v1") throw std::runtime_error("Unexpected model contract");
        if (session.GetInputCount()!=1 || session.GetOutputCount()!=2 ||
            std::string(session.GetInputNameAllocated(0,alloc).get())!="X" ||
            std::string(session.GetOutputNameAllocated(0,alloc).get())!="score" ||
            std::string(session.GetOutputNameAllocated(1,alloc).get())!="peak") throw std::runtime_error("Unexpected IO names");
        auto input_type=session.GetInputTypeInfo(0);
        auto info=input_type.GetTensorTypeAndShapeInfo();
        if (info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT || info.GetShape()!=std::vector<int64_t>{-1,3})
            throw std::runtime_error("Unexpected input shape or type");
        for (std::size_t i=0;i<2;++i) {
            auto type=session.GetOutputTypeInfo(i);
            auto out=type.GetTensorTypeAndShapeInfo();
            if (out.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT || out.GetShape()!=std::vector<int64_t>{-1,1})
                throw std::runtime_error("Unexpected output shape or type");
        }
    }
    Scores operator()(Features& x) {
        const std::array<int64_t,2> shape{1,3};
        auto input=Ort::Value::CreateTensor<float>(memory,x.data(),x.size(),shape.data(),shape.size());
        const char* in[]={"X"}; const char* out[]={"score","peak"};
        auto values=session.Run(Ort::RunOptions{nullptr},in,&input,1,out,2);
        if (values.size()!=2) throw std::runtime_error("Expected two outputs");
        Scores result{};
        for (std::size_t i=0;i<2;++i) {
            if (!values[i].IsTensor()) throw std::runtime_error("Expected output tensor");
            auto info=values[i].GetTensorTypeAndShapeInfo();
            if (info.GetShape()!=std::vector<int64_t>{1,1} || info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
                throw std::runtime_error("Unexpected runtime output shape or type");
            result[i]=values[i].GetTensorData<float>()[0];
        }
        return result;
    }
};
#else
class Runner {
public:
    explicit Runner(const fs::path&) {}
    Scores operator()(Features& x) { return reference(x); }
};
#endif
static Result process(const Frame& f, Runner& run) {
    auto start=Clock::now(); Features x{};
    if (!preprocess(f,x)) return {f.id,"REJECTED"};
    auto t=Clock::now(); Scores y=run(x); auto end=Clock::now();
    auto status=postprocess(y); auto done=Clock::now();
    auto expected=reference(x);
    for (std::size_t i=0;i<2;++i)
        if (std::abs(y[i]-expected[i])>1e-6f+1e-6f*std::abs(expected[i])) throw std::runtime_error("Numerical mismatch");
    return {f.id,status,y[0],y[1],ms(t,end),ms(start,done)};
}
#ifndef REFERENCE_ONLY
static double percentile(const std::vector<double>& sorted,double p) {
    double pos=p*(sorted.size()-1); auto lo=static_cast<std::size_t>(pos);
    auto hi=std::min(lo+1,sorted.size()-1); return sorted[lo]+(pos-lo)*(sorted[hi]-sorted[lo]);
}
static void stats(std::vector<double> times,const char* label) {
    if (times.empty()) throw std::runtime_error("No timing samples");
    double sum=0; for (double t:times) sum+=t;
    std::sort(times.begin(),times.end());
    std::cout<<label<<" ms: n="<<times.size()<<" mean="<<sum/times.size()<<" p50="<<percentile(times,.5)<<" p95="<<percentile(times,.95)<<'\n';
}
#endif
int main(int argc,char** argv) {
    try {
        const fs::path model=fs::absolute(argc>1?argv[1]:"model/integrations.onnx");
        const fs::path root=model.parent_path().parent_path();
        auto frames=load_frames(root/"data"/"sensor_frames.csv");
        Runner run(model);
        for (int i=0;i<10;++i) for (const auto& f:frames) process(f,run);
        std::vector<Result> rows; std::size_t valid=0,warnings=0;
        std::cout<<std::fixed<<std::setprecision(6);
        for (const auto& f:frames) {
            auto r=process(f,run); rows.push_back(r);
            std::cout<<r.id<<','<<r.status<<',';
            if (r.status!="REJECTED") { ++valid; warnings+=r.status=="WARNING"; std::cout<<r.score<<','<<r.peak; }
            std::cout<<'\n';
        }
        if (!valid) throw std::runtime_error("No valid frames to benchmark");
        std::cout<<"Valid="<<valid<<" Rejected="<<rows.size()-valid<<" Warnings="<<warnings<<'\n';
#ifdef REFERENCE_ONLY
        std::cout<<"Reference-only replay: no ONNX execution or runtime benchmark\n";
#else
        std::vector<double> inf,pipe;
        for (int i=0;i<50;++i) for (const auto& f:frames) {
            auto r=process(f,run);
            if (r.status!="REJECTED") { inf.push_back(r.inference_ms); pipe.push_back(r.pipeline_ms); }
        }
        stats(inf,"Inference"); stats(pipe,"Pipeline");
        auto dest=root/"build"/"integration_artifacts"/"cpp_trace.csv";
        fs::create_directories(dest.parent_path());
        std::ofstream file(dest);
        file<<"frame,status,score,peak,inference_ms,pipeline_ms\n"<<std::setprecision(9);
        for (const auto& r:rows) {
            file<<r.id<<','<<r.status<<',';
            if (r.status=="REJECTED") file<<",,,";
            else file<<r.score<<','<<r.peak<<','<<r.inference_ms<<','<<r.pipeline_ms;
            file<<'\n';
        }
        file.close(); if (!file) throw std::runtime_error("Trace write failed");
        std::cout<<"Trace: "<<dest<<"\nONNX integration verification: PASSED\n";
#endif
        return 0;
    } catch (const std::exception& e) { std::cerr<<"Integration failure: "<<e.what()<<'\n'; return 1; }
}

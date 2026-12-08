#pragma once
#include "pipeline.hpp"
#include <onnxruntime_cxx_api.h>
#include <algorithm>
class Engine {
 Ort::Env env{ORT_LOGGING_LEVEL_WARNING,"ros2_integration"};
 Ort::SessionOptions opts;
 Ort::Session session{nullptr};
 public:
 explicit Engine(const std::string& path){opts.SetIntraOpNumThreads(1);session=Ort::Session(env,path.c_str(),opts);}
 std::array<float,3> run(std::vector<float>& x){
 if(x.size()!=3072)throw std::runtime_error("Invalid tensor");
 std::array<int64_t,4> shape{1,3,32,32};auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);auto t=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),shape.data(),shape.size());const char* in[]={"image"};const char* out[]={"rgb_mean"};auto result=session.Run(Ort::RunOptions{nullptr},in,&t,1,out,1);auto info=result[0].GetTensorTypeAndShapeInfo();if(info.GetShape()!=std::vector<int64_t>{1,3}||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Invalid output contract"); auto p=result[0].GetTensorData<float>();std::array<float,3> y{p[0],p[1],p[2]};for(auto v:y)if(!std::isfinite(v)||v< -1e-5||v>1.00001)throw std::runtime_error("Invalid output");return y;}
};

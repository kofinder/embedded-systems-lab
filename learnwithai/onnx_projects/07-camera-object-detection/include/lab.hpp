#pragma once
#include <onnxruntime_cxx_api.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

namespace lab {
inline void require(bool ok, const std::string& why) {
    if (!ok) throw std::runtime_error(why);
}
inline size_t count(const std::vector<int64_t>& shape) {
    size_t n = 1;  // rank-0 scalar contains one element
    for (auto d : shape) {
        require(d > 0, "This lab requires concrete positive dimensions");
        require(static_cast<uint64_t>(d) <= std::numeric_limits<size_t>::max()/n, "Shape overflow");
        n *= static_cast<size_t>(d);
    }
    return n;
}
inline void shape_print(const std::vector<int64_t>& shape) {
    std::cout << '[';
    for (size_t i=0; i<shape.size(); ++i) std::cout << (i ? "," : "") << shape[i];
    std::cout << ']';
}
inline Ort::SessionOptions options(int threads=1) {
    Ort::SessionOptions opts;
    opts.SetIntraOpNumThreads(threads);
    opts.SetGraphOptimizationLevel(GraphOptimizationLevel::ORT_ENABLE_ALL);
    return opts;
}
struct Result {
    std::vector<int64_t> shape;
    std::vector<float> data;
};
class Model {
    Ort::Env env_{ORT_LOGGING_LEVEL_WARNING,"onnx-lab"};
    Ort::Session session_;
    std::string input_, output_;
    std::vector<int64_t> input_shape_, output_shape_;
public:
    explicit Model(const std::string& path): session_(env_, path.c_str(), options()) {
        require(session_.GetInputCount()==1 && session_.GetOutputCount()==1,
                "Expected exactly one input and one output");
        Ort::AllocatorWithDefaultOptions alloc;
        input_=session_.GetInputNameAllocated(0,alloc).get();
        output_=session_.GetOutputNameAllocated(0,alloc).get();
        // Retain the owning TypeInfo while its borrowed tensor metadata is used.
        auto it=session_.GetInputTypeInfo(0), ot=session_.GetOutputTypeInfo(0);
        auto in=it.GetTensorTypeAndShapeInfo(), out=ot.GetTensorTypeAndShapeInfo();
        require(in.GetElementType()==ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT &&
                out.GetElementType()==ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT,"Expected FP32 I/O");
        input_shape_=in.GetShape(); output_shape_=out.GetShape();
    }
    const std::vector<int64_t>& input_shape() const {return input_shape_;}
    const std::vector<int64_t>& output_shape() const {return output_shape_;}
    const std::string& input_name() const {return input_;}
    const std::string& output_name() const {return output_;}
    Result run(std::vector<float>& data,const std::vector<int64_t>& shape) {
        require(shape.size()==input_shape_.size(),"Input rank mismatch");
        for (size_t i=0;i<shape.size();++i)
            require(input_shape_[i]<0 || input_shape_[i]==shape[i],"Input dimension mismatch");
        require(count(shape)==data.size(),"Input buffer length mismatch");
        auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
        // ORT borrows the buffer. Keep data alive and unchanged until Run returns.
        auto tensor=Ort::Value::CreateTensor<float>(memory,data.data(),data.size(),shape.data(),shape.size());
        const char* inputs[]={input_.c_str()}; const char* outputs[]={output_.c_str()};
        auto result=session_.Run(Ort::RunOptions{nullptr},inputs,&tensor,1,outputs,1);
        auto info=result.at(0).GetTensorTypeAndShapeInfo();
        require(info.GetElementType()==ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT,"Output is not FP32");
        const float* p=result[0].GetTensorData<float>();
        const auto n=info.GetElementCount();
        require(n>0,"Empty output not supported in this lab");
        return {info.GetShape(),std::vector<float>(p,p+n)}; // copy before Ort::Value dies
    }
};
inline void near(float a,float b,float eps=1e-5f) {
    require(std::isfinite(a) && std::isfinite(b) && std::abs(a-b)<=eps,
            "Expected "+std::to_string(b)+", got "+std::to_string(a));
}
}

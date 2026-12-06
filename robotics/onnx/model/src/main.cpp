#ifndef REFERENCE_ONLY
#include <onnxruntime_cxx_api.h>
#endif
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using Data = std::vector<float>;
using Shape = std::vector<int64_t>;

static Data reference(const Data& x) {
    Data y;
    for (std::size_t i=0; i<x.size(); i+=3) {
        const float a=x[i], b=x[i+1], c=x[i+2];
        y.push_back(std::max(0.0f, a+2*b-c+0.5f));
        y.push_back(std::max(0.0f, -a+2*c-0.5f));
    }
    return y;
}

static void print(const float* y, int64_t n) {
    std::cout << "Y [" << n << ",2]:";
    for (int64_t i=0; i<n*2; ++i) std::cout << ' ' << y[i];
    std::cout << '\n';
}

int main(int argc, char** argv) {
    try {
#ifndef REFERENCE_ONLY
        const char* path=argc>1?argv[1]:"model/model.onnx";
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"ModelLab");
        Ort::SessionOptions options;
        Ort::Session session(env,path,options);
        Ort::AllocatorWithDefaultOptions allocator;
        auto meta=session.GetModelMetadata();
        auto producer=meta.GetProducerNameAllocated(allocator);
        auto graph=meta.GetGraphNameAllocated(allocator);
        auto lesson=meta.LookupCustomMetadataMapAllocated("lab.embedded.lesson",allocator);
        std::cout << "Model version: " << meta.GetVersion() << '\n';
        std::cout << "Producer: " << (producer?producer.get():"") << '\n';
        std::cout << "Graph: " << (graph?graph.get():"") << '\n';
        std::cout << "Lesson: " << (lesson?lesson.get():"") << '\n';
        if (!lesson || std::string(lesson.get())!="08-model")
            throw std::runtime_error("Unexpected lesson metadata");
        if (session.GetInputCount()!=1 || session.GetOutputCount()!=1 ||
            std::string(session.GetInputNameAllocated(0,allocator).get())!="X" ||
            std::string(session.GetOutputNameAllocated(0,allocator).get())!="Y")
            throw std::runtime_error("Unexpected public IO");
        const char* inputs[]={"X"}; const char* outputs[]={"Y"};
        auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
#else
        (void)argc; (void)argv;
#endif
        const Data samples{1,2,3,-2,0,2,0,0,0,3,-4,1};
        for (int64_t n : {1,2,4}) {
            Data x(samples.begin(),samples.begin()+n*3);
            auto expected=reference(x);
#ifndef REFERENCE_ONLY
            Shape shape{n,3};
            auto input=Ort::Value::CreateTensor<float>(memory,x.data(),x.size(),shape.data(),shape.size());
            auto result=session.Run(Ort::RunOptions{nullptr},inputs,&input,1,outputs,1);
            if (result.size()!=1 || !result[0].IsTensor()) throw std::runtime_error("Expected one tensor");
            auto info=result[0].GetTensorTypeAndShapeInfo();
            if (info.GetShape()!=Shape{n,2} || info.GetElementCount()!=expected.size() ||
                info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
                throw std::runtime_error("Output shape/type mismatch");
            const float* y=result[0].GetTensorData<float>();
            for (std::size_t i=0;i<expected.size();++i)
                if (!std::isfinite(y[i]) || std::abs(y[i]-expected[i])>1e-6f)
                    throw std::runtime_error("Numerical mismatch");
            print(y,n);
#else
            print(expected.data(),n);
#endif
        }
#ifndef REFERENCE_ONLY
        std::cout << "Model inference verification: PASSED\n";
#endif
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Model lab failed: " << e.what() << '\n';
        return 1;
    }
}

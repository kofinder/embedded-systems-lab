#ifndef REFERENCE_ONLY
#include <onnxruntime_cxx_api.h>
#endif
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Data = std::vector<float>;
using Shape = std::vector<int64_t>;
struct Results { Data logits, scores; };

static Results reference(const Data& x, int64_t n) {
    const float w1[3][4] = {{1,0,-1,1},{0,1,1,0},{1,-1,0,1}};
    const float b1[4] = {0,1,0,-1};
    const float w2[4][3] = {{1,0,0},{0,1,0},{0,0,1},{-1,1,0}};
    const float b2[3] = {0.5f,-0.5f,1};
    Results out{Data(n*3), Data(n*3)};
    for (int64_t i=0; i<n; ++i) {
        float hidden[4]{};
        for (int j=0; j<4; ++j) {
            float z=b1[j];
            for (int k=0; k<3; ++k) z+=x[i*3+k]*w1[k][j];
            hidden[j]=std::max(0.0f,z);
        }
        for (int j=0; j<3; ++j) {
            float f=b2[j];
            for (int k=0; k<4; ++k) f+=hidden[k]*w2[k][j];
            out.logits[i*3+j]=f+x[i*3+j]; // residual merge
        }
        const auto start=out.logits.begin()+i*3;
        const float peak=*std::max_element(start,start+3);
        float sum=0;
        for (int j=0; j<3; ++j) {
            out.scores[i*3+j]=std::exp(out.logits[i*3+j]-peak);
            sum+=out.scores[i*3+j];
        }
        for (int j=0; j<3; ++j) out.scores[i*3+j]/=sum;
    }
    return out;
}

static void print_result(const char* name,const float* data,int64_t n) {
    std::cout << name << " [" << n << ",3]:" << std::setprecision(9);
    for (int64_t i=0; i<n*3; ++i) std::cout << ' ' << data[i];
    std::cout << '\n';
}

#ifndef REFERENCE_ONLY
static void verify(const Ort::Value& tensor,const Data& expected,int64_t n,const char* name) {
    if (!tensor.IsTensor()) throw std::runtime_error("Expected tensor");
    auto info=tensor.GetTensorTypeAndShapeInfo();
    if (info.GetShape()!=Shape{n,3} || info.GetElementCount()!=expected.size() ||
        info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
        throw std::runtime_error(std::string(name)+": shape or type mismatch");
    const float* data=tensor.GetTensorData<float>();
    for (std::size_t i=0; i<expected.size(); ++i)
        if (!std::isfinite(data[i]) || std::abs(data[i]-expected[i])>1e-6f+1e-5f*std::abs(expected[i]))
            throw std::runtime_error(std::string(name)+": numerical mismatch");
    print_result(name,data,n);
}
#endif

int main(int argc,char** argv) {
    try {
#ifndef REFERENCE_ONLY
        const char* path=argc>1?argv[1]:"model/graph.onnx";
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"GraphLab");
        Ort::SessionOptions options;
        Ort::Session session(env,path,options);
        if (session.GetInputCount()!=1 || session.GetOutputCount()!=2)
            throw std::runtime_error("Unexpected public IO count");
        Ort::AllocatorWithDefaultOptions allocator;
        if (std::string(session.GetInputNameAllocated(0,allocator).get())!="X" ||
            std::string(session.GetOutputNameAllocated(0,allocator).get())!="L" ||
            std::string(session.GetOutputNameAllocated(1,allocator).get())!="Y")
            throw std::runtime_error("Unexpected IO names");
        auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
        const char* input_names[]={"X"};
        const char* output_names[]={"L","Y"};
#else
        (void)argc; (void)argv;
#endif
        const Data samples{1,2,3,-2,0,2,0,0,0,3,-4,1};
        for (int64_t n : {1,2,4}) {
            Data x(samples.begin(),samples.begin()+n*3);
            auto expected=reference(x,n);
#ifndef REFERENCE_ONLY
            Shape shape{n,3};
            auto input=Ort::Value::CreateTensor<float>(memory,x.data(),x.size(),shape.data(),shape.size());
            auto outputs=session.Run(Ort::RunOptions{nullptr},input_names,&input,1,output_names,2);
            if (outputs.size()!=2) throw std::runtime_error("Unexpected output count");
            verify(outputs[0],expected.logits,n,"L");
            verify(outputs[1],expected.scores,n,"Y");
            const float* y=outputs[1].GetTensorData<float>();
            for (int64_t i=0; i<n; ++i)
                if (std::abs(y[i*3]+y[i*3+1]+y[i*3+2]-1)>1e-6f)
                    throw std::runtime_error("Softmax row sum mismatch");
#else
            print_result("L",expected.logits.data(),n);
            print_result("Y",expected.scores.data(),n);
#endif
        }
#ifndef REFERENCE_ONLY
        std::cout << "Graph inference verification: PASSED\n";
#endif
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Graph lab failed: " << e.what() << '\n';
        return 1;
    }
}

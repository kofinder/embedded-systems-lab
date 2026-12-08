#ifndef REFERENCE_ONLY
#include <onnxruntime_cxx_api.h>
#endif
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <string>

using Data = std::vector<float>;
using Shape = std::vector<int64_t>;

// Independent reference values for the original model, not runtime inputs.
static Data reference(const Data& x, int64_t n) {
    const float w[3][2] = {{1,2},{3,4},{5,6}};
    const float b[2] = {0.5f,-1.0f};
    Data y(static_cast<std::size_t>(n*2));
    for (int64_t i=0; i<n; ++i) {
        for (int64_t j=0; j<2; ++j) {
            float sum = b[j];
            for (int64_t k=0; k<3; ++k) sum += x[i*3+k]*w[k][j];
            y[i*2+j] = sum;
        }
    }
    return y;
}

static void print_result(const float* y, int64_t n) {
    std::cout << "Y [" << n << ",2]:";
    for (int64_t i=0; i<n*2; ++i) std::cout << ' ' << y[i];
    std::cout << '\n';
}

#ifndef REFERENCE_ONLY
static void run_case(Ort::Session& session, Data& x, int64_t n, const Data& expected) {
    const Shape xshape{n,3}, yshape{n,2};
    auto memory = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    auto input = Ort::Value::CreateTensor<float>(memory, x.data(), x.size(), xshape.data(), xshape.size());
    // W and B are not supplied: the session loads them from the ONNX file.
    const char* names[]{"X"};
    const char* outputs[]{"Y"};
    auto result = session.Run(Ort::RunOptions{nullptr}, names, &input, 1, outputs, 1);
    if (result.size()!=1 || !result[0].IsTensor()) throw std::runtime_error("Missing tensor output");
    auto info = result[0].GetTensorTypeAndShapeInfo();
    if (info.GetShape()!=yshape || info.GetElementCount()!=expected.size() ||
        info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
        throw std::runtime_error("Output type or shape mismatch");
    const float* y = result[0].GetTensorData<float>();
    for (std::size_t i=0; i<expected.size(); ++i) {
        if (!std::isfinite(y[i]) || std::abs(y[i]-expected[i])>1e-6f+1e-6f*std::abs(expected[i]))
            throw std::runtime_error("Output value mismatch at index " + std::to_string(i));
    }
    print_result(y,n);
}
#endif

int main(int argc, char** argv) {
    try {
#ifndef REFERENCE_ONLY
        const char* path = argc>1 ? argv[1] : "model/initializer.onnx";
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"InitializerLab");
        Ort::SessionOptions options;
        Ort::Session session(env,path,options);
        Ort::AllocatorWithDefaultOptions allocator;
        if (session.GetInputCount()!=1 || session.GetOutputCount()!=1 || session.GetOverridableInitializerCount()!=0)
            throw std::runtime_error("Unexpected model IO contract");
        auto name = session.GetInputNameAllocated(0,allocator);
        if (std::string(name.get())!="X") throw std::runtime_error("Unexpected input name");
        std::cout << "Runtime inputs: " << name.get() << " (W and B stored in model)\n";
#else
        (void)argc; (void)argv;
#endif
        for (int64_t n : {1,2,4}) {
            Data x(static_cast<std::size_t>(n*3));
            for (std::size_t i=0; i<x.size(); ++i) x[i]=static_cast<float>(i+1);
            const auto expected=reference(x,n);
#ifndef REFERENCE_ONLY
            run_case(session,x,n,expected);
#else
            print_result(expected.data(),n);
#endif
        }
#ifndef REFERENCE_ONLY
        std::cout << "Inference verification: PASSED\n";
#endif
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Initializer lab failed: " << e.what() << '\n';
        return 1;
    }
}

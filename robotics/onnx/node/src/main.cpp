#include <onnxruntime_cxx_api.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

struct Trace {
    std::array<float, 6> z{}, m{}, r{}, y{};
};

static Trace reference(const std::array<float,6>& x,
                       const std::array<float,3>& b) {
    Trace t;
    for (std::size_t i = 0; i < x.size(); ++i) {
        t.z[i] = x[i] + b[i % 3];
        t.m[i] = t.z[i] * b[i % 3];
        t.r[i] = t.m[i] + t.z[i];
        t.y[i] = std::max(0.0f, t.r[i]);
    }
    return t;
}

static void print_matrix(const char* name, const float* data) {
    std::cout << name << " [2, 3]\n";
    for (std::size_t i = 0; i < 6; ++i)
        std::cout << data[i] << ((i + 1) % 3 == 0 ? '\n' : ' ');
}

static void verify(Ort::Session& session, std::array<float,6> x,
                   std::array<float,3> b) {
    const std::array<int64_t,2> x_shape{2,3};
    const std::array<int64_t,1> b_shape{3};
    auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    std::array<Ort::Value,2> inputs{
        Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),x_shape.data(),x_shape.size()),
        Ort::Value::CreateTensor<float>(mem,b.data(),b.size(),b_shape.data(),b_shape.size())
    };
    const char* input_names[] = {"X", "B"};
    const char* output_names[] = {"Y"};
    auto outputs = session.Run(Ort::RunOptions{nullptr}, input_names, inputs.data(),
                               inputs.size(), output_names, 1);
    const auto& value = outputs.at(0);
    if (!value.IsTensor()) throw std::runtime_error("Y is not a tensor");
    const auto info = value.GetTensorTypeAndShapeInfo();
    if (info.GetShape() != std::vector<int64_t>{2,3} || info.GetElementCount() != 6 ||
        info.GetElementType() != ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
        throw std::runtime_error("Y shape/type mismatch");
    const auto expected = reference(x,b);
    const float* y = value.GetTensorData<float>();
    for (std::size_t i = 0; i < expected.y.size(); ++i) {
        if (!std::isfinite(y[i]) || std::abs(y[i] - expected.y[i]) >
            1e-6f + 1e-6f * std::abs(expected.y[i]))
            throw std::runtime_error("Y numeric mismatch");
    }
    print_matrix("X", x.data());
    std::cout << "B [3]: " << b[0] << ' ' << b[1] << ' ' << b[2] << '\n';
}

int main(int argc, char* argv[]) {
    if (argc != 2) {
        std::cerr << "Usage: " << argv[0] << " <model.onnx>\n";
        return 1;
    }
    const std::string model_path = argv[1];
    Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "test");
    Ort::SessionOptions session_options;
    session_options.SetIntraOpNumThreads(1);
    session_options.SetGraphOptimizationLevel(GraphOptimizationLevel::ORT_ENABLE_EXTENDED);
    Ort::Session session(env, model_path.c_str(), session_options);
    std::array<float,6> x{1.0f, 2.0f, 3.0f, 4.0f, 5.0f, 6.0f};
    std::array<float,3> b{0.5f, -1.0f, 2.0f};
    verify(session, x, b);
    return 0;
}
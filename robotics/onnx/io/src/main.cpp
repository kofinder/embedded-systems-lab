#ifndef REFERENCE_ONLY
#include <onnxruntime_cxx_api.h>
#endif
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Data = std::vector<float>;
using Shape = std::vector<int64_t>;
struct Result { std::string name; Shape shape; Data data; };

static std::vector<Result> reference(const Data& x, const Data& b, float gain, int64_t n) {
    Data y(x.size()), score(static_cast<std::size_t>(n), 0.0f);
    for (std::size_t i = 0; i < x.size(); ++i) {
        y[i] = (x[i] + b[i % 3]) * gain;
        score[i / 3] += y[i] * b[i % 3];
    }
    return {{"Y", {n, 3}, y}, {"score", {n}, score}};
}

static void print(const Result& result, const float* data) {
    std::cout << result.name << " [";
    for (std::size_t i=0; i<result.shape.size(); ++i)
        std::cout << (i ? "," : "") << result.shape[i];
    std::cout << "]:";
    for (std::size_t i=0; i<result.data.size(); ++i) std::cout << ' ' << data[i];
    std::cout << '\n';
}

#ifndef REFERENCE_ONLY
static void metadata(Ort::Session& session) {
    Ort::AllocatorWithDefaultOptions allocator;
    for (bool input : {true, false}) {
        const auto count = input ? session.GetInputCount() : session.GetOutputCount();
        for (std::size_t i = 0; i < count; ++i) {
            auto name = input ? session.GetInputNameAllocated(i, allocator) : session.GetOutputNameAllocated(i, allocator);
            auto type = input ? session.GetInputTypeInfo(i) : session.GetOutputTypeInfo(i);
            auto info = type.GetTensorTypeAndShapeInfo();
            const auto shape = info.GetShape();
            std::vector<const char*> symbols(shape.size(), nullptr);
            if (!shape.empty()) info.GetSymbolicDimensions(symbols.data(), symbols.size());
            std::cout << (input ? "Input " : "Output ") << name.get() << " type="
                      << info.GetElementType() << " shape=[";
            for (std::size_t j=0; j<shape.size(); ++j) {
                if (j) std::cout << ',';
                if (shape[j] >= 0) std::cout << shape[j];
                else if (symbols[j] && *symbols[j]) std::cout << symbols[j];
                else std::cout << '?';
            }
            std::cout << "]\n";
        }
    }
}

static void verify(const Ort::Value& actual, const Result& expected) {
    if (!actual.IsTensor()) throw std::runtime_error(expected.name + ": not a tensor");
    auto info = actual.GetTensorTypeAndShapeInfo();
    if (info.GetShape() != expected.shape || info.GetElementCount() != expected.data.size() ||
        info.GetElementType() != ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
        throw std::runtime_error(expected.name + ": shape/type mismatch");
    const auto* data = actual.GetTensorData<float>();
    for (std::size_t i = 0; i < expected.data.size(); ++i)
        if (!std::isfinite(data[i]) || std::abs(data[i] - expected.data[i]) > 1e-6f + 1e-6f*std::abs(expected.data[i]))
            throw std::runtime_error(expected.name + ": value mismatch");
}

static void run_case(Ort::Session& session, Data& x, Data& b, float& gain, int64_t n,
                     const std::vector<Result>& expected) {
    const Shape xs{n, 3}, bs{3};
    auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    // User-owned buffers remain valid until after the Run calls.
    std::array<Ort::Value, 3> inputs{
        Ort::Value::CreateTensor<float>(mem, x.data(), x.size(), xs.data(), xs.size()),
        Ort::Value::CreateTensor<float>(mem, b.data(), b.size(), bs.data(), bs.size()),
        Ort::Value::CreateTensor<float>(mem, &gain, 1, nullptr, 0)}; // rank-0 scalar
    const char* names[]{"X", "B", "gain"};
    const char* outputs[]{"Y", "score"};
    auto actual = session.Run(Ort::RunOptions{nullptr}, names, inputs.data(), inputs.size(), outputs, 2);
    for (std::size_t i=0; i<expected.size(); ++i) {
        verify(actual[i], expected[i]);
        print(expected[i], actual[i].GetTensorData<float>());
    }
    const char* selected[]{"score"};
    auto one = session.Run(Ort::RunOptions{nullptr}, names, inputs.data(), inputs.size(), selected, 1);
    verify(one.at(0), expected[1]);
    const char* reverse[]{"score", "Y"};
    auto both = session.Run(Ort::RunOptions{nullptr}, names, inputs.data(), inputs.size(), reverse, 2);
    verify(both.at(0), expected[1]); verify(both.at(1), expected[0]);
    std::cout << "Inference verification: PASSED\n";
}
#endif

int main(int argc, char** argv) {
    try {
#ifndef REFERENCE_ONLY
        const char* path = argc > 1 ? argv[1] : "model/io.onnx";
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "IOLab");
        Ort::SessionOptions options;
        Ort::Session session(env, path, options);
        metadata(session);
#else
        (void)argc; (void)argv;
#endif
        for (int64_t n : {1, 2, 4}) {
            Data x(static_cast<std::size_t>(n*3));
            for (std::size_t i=0; i<x.size(); ++i) x[i] = static_cast<float>(i+1);
            Data b{1, 2, 3}; float gain = 2;
            auto expected = reference(x, b, gain, n);
            std::cout << "\n=== Runtime batch N=" << n << " ===\n";
#ifndef REFERENCE_ONLY
            run_case(session, x, b, gain, n, expected);
#else
            for (const auto& result : expected) print(result, result.data.data());
#endif
        }
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "IO lab failed: " << ex.what() << '\n';
        return 1;
    }
}

#include <onnxruntime_cxx_api.h>

#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

// The Ort::Value owns or references the tensor storage. Never use its
// data pointer after the value (or its external backing buffer) is destroyed.
static void describe(const char* label, const Ort::Value& value) {
    const auto info = value.GetTensorTypeAndShapeInfo();
    const auto shape = info.GetShape();
    const auto count = info.GetElementCount();
    if (info.GetElementType() != ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT) {
        throw std::runtime_error("Expected FLOAT tensor");
    }
    std::cout << "=== " << label << " ===\nShape: [";
    for (std::size_t i = 0; i < shape.size(); ++i) {
        if (i) std::cout << ", ";
        std::cout << shape[i];
    }
    std::cout << "]\nRank: " << shape.size() << "\nElements: " << count
              << "\nType: float32\nBytes: " << count * sizeof(float) << '\n';
    const float* data = value.GetTensorData<float>();
    if (shape.size() == 2 && shape[1] > 0) {
        const auto cols = static_cast<std::size_t>(shape[1]);
        for (std::size_t i = 0; i < count; ++i) {
            std::cout << data[i] << ((i + 1) % cols == 0 ? "\n" : " ");
        }
    } else {
        for (std::size_t i = 0; i < count; ++i) std::cout << data[i] << ' ';
        std::cout << '\n';
    }
}

int main(int argc, char** argv) {
    try {
        const std::string path = argc > 1 ? argv[1] : "model/tensor.onnx";
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "TensorLab");
        Ort::SessionOptions options;
        options.SetIntraOpNumThreads(1);
        // Default CPU execution provider; no GPU is necessary.
        Ort::Session session(env, path.c_str(), options);

        std::array<int64_t, 2> shape{2, 3};
        std::array<float, 6> data{1, 2, 3, 4, 5, 6};
        auto memory = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        // Wrap existing contiguous memory, without copying the input buffer.
        // data and memory stay alive throughout inference.
        auto input = Ort::Value::CreateTensor<float>(
            memory, data.data(), data.size(), shape.data(), shape.size());
        describe("Input X", input);

        const char* input_names[] = {"X"};
        const char* output_names[] = {"Y"};
        auto outputs = session.Run(Ort::RunOptions{nullptr}, input_names, &input,
                                   1, output_names, 1);
        const auto& output = outputs.at(0);
        describe("Output Y", output);
        const auto info = output.GetTensorTypeAndShapeInfo();
        if (info.GetShape() != std::vector<int64_t>(shape.begin(), shape.end()) ||
            info.GetElementCount() != data.size() ||
            !std::equal(data.begin(), data.end(), output.GetTensorData<float>())) {
            throw std::runtime_error("Tensor verification failed");
        }
        std::cout << "Tensor verification: PASSED\n";
        return 0;
    } catch (const std::exception& ex) {
        std::cerr << "Error: " << ex.what() << '\n';
        return 1;
    }
}

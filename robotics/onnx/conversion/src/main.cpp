#include <onnxruntime_cxx_api.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace fs = std::filesystem;

int main(int argc, char** argv) {
    try {
        const fs::path model_path = fs::absolute(argc > 1 ? argv[1] : "model/conversion.onnx");
        const auto fixture = model_path.parent_path().parent_path() / "build/conversion_artifacts/reference.txt";
        std::ifstream in(fixture);
        int count = 0;
        if (!(in >> count) || count != 3)
            throw std::runtime_error("Missing/invalid PyTorch reference fixture; run make generate first.");
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "conversion");
        Ort::SessionOptions options;
        options.SetIntraOpNumThreads(1);
        Ort::Session session(env, model_path.c_str(), options);
        auto memory = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
        const char* input_names[] = {"X"};
        const char* output_names[] = {"Y"};
        for (int c = 0; c < count; ++c) {
            int64_t n = 0;
            if (!(in >> n) || n != (c == 0 ? 1 : c == 1 ? 2 : 8))
                throw std::runtime_error("Invalid reference batch size.");
            std::vector<float> x(static_cast<size_t>(n)*3), expected(static_cast<size_t>(n)*2);
            for (auto& v : x) if (!(in >> v) || !std::isfinite(v)) throw std::runtime_error("Invalid input fixture");
            for (auto& v : expected) if (!(in >> v) || !std::isfinite(v)) throw std::runtime_error("Invalid output fixture");
            const int64_t shape[] = {n, 3};
            auto tensor = Ort::Value::CreateTensor<float>(memory, x.data(), x.size(), shape, 2);
            auto output = session.Run(Ort::RunOptions{nullptr}, input_names, &tensor, 1, output_names, 1);
            auto info = output.at(0).GetTensorTypeAndShapeInfo();
            if (info.GetShape() != std::vector<int64_t>{n, 2} || info.GetElementType() != ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
                throw std::runtime_error("Output type or shape mismatch");
            const float* actual = output[0].GetTensorData<float>();
            float max_error = 0;
            for (size_t i = 0; i < expected.size(); ++i) {
                const float error = std::abs(actual[i]-expected[i]);
                if (!std::isfinite(actual[i]) || error > 1e-5f + 1e-5f*std::abs(expected[i]))
                    throw std::runtime_error("ONNX output differs from PyTorch reference");
                max_error = std::max(max_error, error);
            }
            std::cout << "Batch " << n << ": max export error=" << max_error << '\n';
            for (int64_t r = 0; r < n; ++r)
                std::cout << actual[r*2] << ' ' << actual[r*2+1] << '\n';
        }
        std::cout << "PyTorch / native ONNX Runtime parity: PASSED\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Conversion verification failed: " << e.what() << '\n';
        return 1;
    }
}

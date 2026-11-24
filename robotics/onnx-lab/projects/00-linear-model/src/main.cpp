
#include <onnxruntime_cxx_api.h>

#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>


int main(int argc, char* argv[])
{
    if (argc < 2)
    {
        std::cerr
            << "Usage: onnx_linear <model> [input]\n";

        return EXIT_FAILURE;
    }

    try
    {
        const char* modelPath = argv[1];

        const float inputValue =
            argc >= 3 ? std::stof(argv[2]) : 5.0F;

        // 1. Initialize ONNX Runtime
        Ort::Env env(
            ORT_LOGGING_LEVEL_WARNING,
            "ONNXLinearModel"
        );

        // 2. Configure session
        Ort::SessionOptions sessionOptions;

        sessionOptions.SetIntraOpNumThreads(1);

        sessionOptions.SetGraphOptimizationLevel(
            GraphOptimizationLevel::ORT_ENABLE_ALL
        );

        // 3. Load ONNX model
        Ort::Session session(
            env,
            modelPath,
            sessionOptions
        );

        // 4. Prepare input data
        std::array<float, 1> inputData{
            inputValue
        };

        std::array<int64_t, 1> inputShape{
            1
        };

        // 5. Describe CPU memory
        auto memoryInfo = Ort::MemoryInfo::CreateCpu(
            OrtArenaAllocator,
            OrtMemTypeDefault
        );

        // 6. Create input tensor
        auto inputTensor =
            Ort::Value::CreateTensor<float>(
                memoryInfo,
                inputData.data(),
                inputData.size(),
                inputShape.data(),
                inputShape.size()
            );

        const char* inputNames[] = {
            "x"
        };

        const char* outputNames[] = {
            "y"
        };

        // 7. Execute inference
        auto outputTensors = session.Run(
            Ort::RunOptions{nullptr},
            inputNames,
            &inputTensor,
            1,
            outputNames,
            1
        );

        // 8. Read output
        const float* outputData =
            outputTensors[0].GetTensorData<float>();

        // 9. Display result
        std::cout
            << "=== ONNX C++ INFERENCE ===\n";

        std::cout
            << "Runtime version: "
            << OrtGetApiBase()->GetVersionString()
            << '\n';

        std::cout
            << "Model: " << modelPath << '\n';

        std::cout
            << "Input: " << inputData[0] << '\n';

        std::cout
            << "Output: " << outputData[0] << '\n';

        std::cout
            << "Inference: SUCCESS\n";

        return EXIT_SUCCESS;
    }
    catch (const Ort::Exception& exception)
    {
        std::cerr
            << "ONNX Runtime error: "
            << exception.what()
            << '\n';

        return EXIT_FAILURE;
    }
    catch (const std::exception& exception)
    {
        std::cerr
            << "Application error: "
            << exception.what()
            << '\n';

        return EXIT_FAILURE;
    }
}

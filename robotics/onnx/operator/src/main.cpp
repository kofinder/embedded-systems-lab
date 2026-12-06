#include <onnxruntime_cxx_api.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstddef>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>



struct Expected {
    const char* name;
    std::vector<int64_t> shape;
    std::vector<float> data;
};

// Independent C++ reference calculations: no ONNX calls here.
static std::vector<Expected> reference(const std::array<float, 6>& a,
                                       const std::array<float, 3>& b) {
    std::vector<Expected> e{
        {"add", {2,3}, {}}, {"sub", {2,3}, {}},
        {"mul", {2,3}, {}}, {"div", {2,3}, {}},
        {"matmul", {2}, {}}, {"relu", {2,3}, {}},
        {"sigmoid", {2,3}, {}}, {"softmax", {2,3}, {}},
        {"reshape", {3,2}, {}}, {"transpose", {3,2}, {}},
        {"reduce_sum", {2}, {}}
    };
    for (std::size_t i = 0; i < a.size(); ++i) {
        const float x = a[i], y = b[i % 3];
        e[0].data.push_back(x+y);
        e[1].data.push_back(x-y);
        e[2].data.push_back(x*y);
        e[3].data.push_back(x/y);
        e[5].data.push_back(std::max(0.0f, x));
        e[6].data.push_back(1.0f/(1.0f+std::exp(-x)));
        e[8].data.push_back(x);
    }
    for (std::size_t r = 0; r < 2; ++r) {
        float dot = 0, sum = 0, denom = 0;
        std::array<float, 3> exp{};
        const float max = *std::max_element(a.begin()+r*3, a.begin()+r*3+3);
        for (std::size_t c = 0; c < 3; ++c) {
            const float x = a[r*3+c];
            dot += x*b[c]; sum += x;
            exp[c] = std::exp(x-max); denom += exp[c];
        }
        e[4].data.push_back(dot);
        e[10].data.push_back(sum);
        for (float x : exp) e[7].data.push_back(x/denom);
    }
    for (std::size_t c = 0; c < 3; ++c)
        for (std::size_t r = 0; r < 2; ++r) e[9].data.push_back(a[r*3+c]);
    return e;
}

static void verify(Ort::Session& session, std::array<float,6> a,
                   std::array<float,3> b, bool verbose) {
    const std::array<int64_t,2> a_shape{2,3};
    const std::array<int64_t,1> b_shape{3};
    auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    // Input buffers remain alive until inference completes.
    std::array<Ort::Value,2> inputs{
        Ort::Value::CreateTensor<float>(mem, a.data(), a.size(), a_shape.data(), a_shape.size()),
        Ort::Value::CreateTensor<float>(mem, b.data(), b.size(), b_shape.data(), b_shape.size())
    };
    const char* input_names[] = {"A", "B"};
    const auto expected = reference(a,b);
    std::vector<const char*> output_names;
    for (const auto& item : expected) output_names.push_back(item.name);
    auto outputs = session.Run(Ort::RunOptions{nullptr}, input_names, inputs.data(),
                               inputs.size(), output_names.data(), output_names.size());
    for (std::size_t i=0; i<expected.size(); ++i) {
        const auto& want = expected[i];
        const auto& value = outputs.at(i);
        const auto info = value.GetTensorTypeAndShapeInfo();
        if (info.GetShape()!=want.shape || info.GetElementCount()!=want.data.size() ||
            info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)
            throw std::runtime_error(std::string(want.name)+": shape/type mismatch");
        const auto* data = value.GetTensorData<float>();
        if (verbose) {
            std::cout << '\n' << want.name << " shape=[";
            for (std::size_t j=0; j<want.shape.size(); ++j) std::cout << (j?", ":"") << want.shape[j];
            std::cout << "]\n";
        }
        for (std::size_t j=0; j<want.data.size(); ++j) {
            const float tolerance = 1e-6f + 1e-5f*std::abs(want.data[j]);
            if (!std::isfinite(data[j]) || std::abs(data[j]-want.data[j])>tolerance)
                throw std::runtime_error(std::string(want.name)+": numeric mismatch");
            if (verbose) {
                const std::size_t width = static_cast<std::size_t>(want.shape.back());
                std::cout << data[j] << ((j+1)%width==0 ? '\n' : ' ');
            }
        }
        if (verbose) std::cout << "PASS\n";
    }
}

int main(int argc, char const *argv[]) {
    try {
        const std::string path = argc>1 ? argv[1] : "model/operator.onnx";
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING, "OperatorLab");
        Ort::SessionOptions opts;
        opts.SetIntraOpNumThreads(1);
        Ort::Session session(env, path.c_str(), opts);
        verify(session, {-2,0,2,3,-4,6}, {1,2,3}, true);
        verify(session, {-1,1,3,4,-3,7}, {2,3,4}, false);
        std::cout << "\nAll 11 operators passed on both input cases.\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << '\n';
        return 1;
    }
}
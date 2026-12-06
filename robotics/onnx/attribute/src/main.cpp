#ifndef REFERENCE_ONLY

#include <onnxruntime_cxx_api.h>
#endif
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

using Shape = std::vector<int64_t>;
using Data = std::vector<float>;
struct Result { std::string name; Shape shape; Data data; };


static Data softmax(const Data& x, int axis) {
    Data y(6);
    const int groups = axis == 1 ? 2 : 3;
    const int count = axis == 1 ? 3 : 2;
    for (int g = 0; g < groups; ++g) {
        auto index = [=](int k) { return axis == 1 ? g*3+k : k*3+g; };
        float maxv = x[index(0)];
        for (int k = 1; k < count; ++k) maxv = std::max(maxv, x[index(k)]);
        float sum = 0;
        for (int k = 0; k < count; ++k) {
            y[index(k)] = std::exp(x[index(k)] - maxv);
            sum += y[index(k)];
        }
        for (int k = 0; k < count; ++k) y[index(k)] /= sum;
    }
    return y;
}


static Data pool(const Data& p, int stride, int oh, int ow) {
    Data y;
    for (int r = 0; r < oh; ++r) for (int c = 0; c < ow; ++c) {
        float v = -std::numeric_limits<float>::infinity();
        for (int i = 0; i < 2; ++i) for (int j = 0; j < 2; ++j) {
            int h = r*stride+i, w = c*stride+j;
            if (h < 3 && w < 4) v = std::max(v,p[h*4+w]);
        }
        y.push_back(v);
    }
    return y;
}


static std::vector<Result> reference(const Data& x, const Data& p) {
    Data ld, lc, t, r;
    for (float v : x) {
        ld.push_back(v >= 0 ? v : 0.01f*v);
        lc.push_back(v >= 0 ? v : 0.2f*v);
    }
    for (int c=0;c<3;++c) for(int i=0;i<2;++i) t.push_back(x[i*3+c]);
    for (int i=0;i<2;++i) r.push_back(x[i*3]+x[i*3+1]+x[i*3+2]);
    return {{"L_default",{2,3},ld}, {"L_custom",{2,3},lc},
            {"S_rows",{2,3},softmax(x,1)}, {"S_cols",{2,3},softmax(x,0)},
            {"T_same",{2,3},x}, {"T_swap",{3,2},t},
            {"R_keep",{2,1},r}, {"R_drop",{2},r},
            {"P_slide",{1,1,2,3},pool(p,1,2,3)},
            {"P_stride",{1,1,2,2},pool(p,2,2,2)}};
}


static void print(const Result& r, const float* values) {
    std::cout << r.name << " [";
    for (std::size_t i=0;i<r.shape.size();++i) std::cout << (i ? "," : "") << r.shape[i];
    std::cout << "]:";
    for (std::size_t i=0;i<r.data.size();++i) std::cout << ' ' << values[i];
    std::cout << '\n';
}



#ifndef REFERENCE_ONLY
static void verify(Ort::Session& session, Data& x, Data& p, const std::vector<Result>& expected) {
    auto mem = Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault);
    const Shape xs{2,3}, ps{1,1,3,4};
    Ort::Value x_tensor = Ort::Value::CreateTensor<float>(mem, x.data(), x.size(), xs.data(), xs.size());
    Ort::Value p_tensor = Ort::Value::CreateTensor<float>(mem, p.data(), p.size(), ps.data(), ps.size());
    std::array<Ort::Value,2> inputs{std::move(x_tensor), std::move(p_tensor)};
    std::vector<const char*> input_names{"X","P"};
    std::vector<const char*> output_names;
    for (const auto& r : expected) output_names.push_back(r.name.c_str());
    auto output_tensors = session.Run(Ort::RunOptions{nullptr}, input_names.data(), inputs.data(), inputs.size(), output_names.data(), output_names.size());
    for (std::size_t i=0;i<expected.size();++i) {
        const auto& r = expected[i];
        auto& tensor = output_tensors[i];
        float* values = tensor.GetTensorMutableData<float>();
        print(r, values);
        if (tensor.GetTensorTypeAndShapeInfo().GetShape() != r.shape) {
            throw std::runtime_error("Shape mismatch for " + r.name);
        }
        for (std::size_t j=0;j<r.data.size();++j) {
            if (std::abs(values[j] - r.data[j]) > 1e-6f + 1e-5f * std::abs(r.data[j])) {
                throw std::runtime_error("Value mismatch for " + r.name + " at index " + std::to_string(j));
            }
        }
    }
}
#endif


int main(int argc, char** argv) {
    try {
#ifndef REFERENCE_ONLY
        const std::string path=argc>1?argv[1]:"model/attribute.onnx";
        Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"AttributeLab");
        Ort::SessionOptions options;
        options.SetIntraOpNumThreads(1);
        Ort::Session session(env,path.c_str(),options);
        if(session.GetInputCount()!=2 || session.GetOutputCount()!=10)
            throw std::runtime_error("Unexpected model interface");
#else
        (void)argc; (void)argv;
#endif
        Data x{-2,0,2,3,-4,6}, p{1,2,3,4,5,6,7,8,9,10,11,12};
        for (int i=1;i<=2;++i) {
            std::cout << "Case " << i << '\n';
            auto expected=reference(x,p);
#ifndef REFERENCE_ONLY
            verify(session,x,p,expected);
#else
            for(const auto& r:expected) print(r,r.data.data());
#endif
            for(auto& v:x) v=-v;
            for(auto& v:p) v=-v;
        }
#ifndef REFERENCE_ONLY
        std::cout << "PASS: all 10 ONNX outputs verified for both cases.\n";
#else
        std::cout << "Reference calculations only (no runtime test).\n";
#endif
        return 0;
    } catch(const std::exception& e) {
        std::cerr << "Error: " << e.what() << '\n'; return 1;
    }
}

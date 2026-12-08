#include <onnxruntime_cxx_api.h>
#include <opencv2/core.hpp>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <sstream>
#include <cstdint>
#include <string>
#include <vector>
namespace fs = std::filesystem;
using Clock = std::chrono::steady_clock;
constexpr int S=224, K=1000;
const std::vector<int64_t> input_shape{1,3,S,S}, output_shape{1,K};
struct Image { cv::Mat crop; std::vector<float> data; };
Image preprocess(const fs::path& path) {
    auto bgr=cv::imread(path.string(),cv::IMREAD_COLOR|cv::IMREAD_IGNORE_ORIENTATION);
    if(bgr.empty()) throw std::runtime_error("Cannot decode image: "+path.string());
    const int shortest=std::min(bgr.rows,bgr.cols);
    const int h=static_cast<int>(int64_t(bgr.rows)*256/shortest);
    const int w=static_cast<int>(int64_t(bgr.cols)*256/shortest);
    cv::Mat rgb,resized;
    cv::cvtColor(bgr,rgb,cv::COLOR_BGR2RGB);
    cv::resize(rgb,resized,cv::Size(w,h),0,0,cv::INTER_LINEAR_EXACT);
    Image image{resized(cv::Rect((w-S)/2,(h-S)/2,S,S)).clone(),std::vector<float>(3*S*S)};
    constexpr float mean[]{.485f,.456f,.406f}, stddev[]{.229f,.224f,.225f};
    for(int c=0;c<3;++c) for(int y=0;y<S;++y) for(int x=0;x<S;++x)
        image.data[c*S*S+y*S+x]=(image.crop.at<cv::Vec3b>(y,x)[c]/255.f-mean[c])/stddev[c];
    return image;
}
std::vector<float> read_reference(const fs::path& path, size_t count) {
    std::ifstream in(path); std::vector<float> values; float v;
    while(in>>v) values.push_back(v);
    if(!in.eof() || values.size()!=count) throw std::runtime_error("Bad reference: "+path.string());
    return values;
}
void verify(const std::vector<float>& actual,const std::vector<float>& expected,float atol,float rtol) {
    if(actual.size()!=expected.size()) throw std::runtime_error("Reference size mismatch");
    for(size_t i=0;i<actual.size();++i)
        if(!std::isfinite(actual[i]) || !std::isfinite(expected[i]) || std::abs(actual[i]-expected[i])>atol+rtol*std::abs(expected[i]))
            throw std::runtime_error("Parity mismatch at index "+std::to_string(i)+" actual="+std::to_string(actual[i])+" reference="+std::to_string(expected[i]));
}
std::vector<std::pair<int,double>> top5(const std::vector<float>& logits) {
    if(logits.size()!=K || !std::all_of(logits.begin(),logits.end(),[](float v){return std::isfinite(v);})) throw std::runtime_error("Invalid logits");
    const double maximum=*std::max_element(logits.begin(),logits.end());
    std::vector<double> p(K); double sum=0;
    for(int i=0;i<K;++i) {p[i]=std::exp(double(logits[i])-maximum);sum+=p[i];}
    std::vector<int> indices(K);std::iota(indices.begin(),indices.end(),0);
    std::stable_sort(indices.begin(),indices.end(),[&](int a,int b){return p[a]>p[b];});
    std::vector<std::pair<int,double>> result;
    for(int j=0;j<5;++j) result.emplace_back(indices[j],p[indices[j]]/sum);
    return result;
}
void annotate(const Image& image,const std::vector<std::pair<int,double>>& results,const std::vector<std::string>& labels,const fs::path& path) {
    cv::Mat bgr,large,canvas;
    cv::cvtColor(image.crop,bgr,cv::COLOR_RGB2BGR);
    cv::resize(bgr,large,cv::Size(448,448));
    cv::copyMakeBorder(large,canvas,0,150,0,240,cv::BORDER_CONSTANT,cv::Scalar(25,25,25));
    cv::putText(canvas,"MobileNetV3-Small | Top-5",{12,475},cv::FONT_HERSHEY_SIMPLEX,.65,{255,255,255},1,cv::LINE_AA);
    for(size_t j=0;j<results.size();++j){auto [i,p]=results[j];std::ostringstream line;line<<j+1<<". "<<labels[i]<<": "<<std::fixed<<std::setprecision(2)<<p*100<<"%";
        cv::putText(canvas,line.str(),{12,500+21*int(j)},cv::FONT_HERSHEY_SIMPLEX,.5,{235,235,235},1,cv::LINE_AA);}
    if(!cv::imwrite(path.string(),canvas)) throw std::runtime_error("Cannot write annotation");
}
int main(int argc,char** argv) try {
    if(argc!=2) throw std::runtime_error("Usage: computer_vision_demo MODEL_PATH");
    const fs::path model=fs::absolute(argv[1]); const auto root=model.parent_path().parent_path();
    const auto art=root/"build"/"vision_artifacts";
    std::ifstream label_file(art/"labels.txt");std::vector<std::string> labels;std::string line;
    while(std::getline(label_file,line)) labels.push_back(line);
    if(labels.size()!=K) throw std::runtime_error("Invalid label file; run make generate");
    Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"computer_vision");Ort::SessionOptions options;options.SetIntraOpNumThreads(1);
    Ort::Session session(env,model.c_str(),options);Ort::AllocatorWithDefaultOptions allocator;
    if(session.GetInputCount()!=1 || session.GetOutputCount()!=1) throw std::runtime_error("Unexpected port count");
    auto in_name=session.GetInputNameAllocated(0,allocator),out_name=session.GetOutputNameAllocated(0,allocator);
    auto in_type=session.GetInputTypeInfo(0),out_type=session.GetOutputTypeInfo(0);
    auto in_info=in_type.GetTensorTypeAndShapeInfo(),out_info=out_type.GetTensorTypeAndShapeInfo();
    if(std::string(in_name.get())!="image" || std::string(out_name.get())!="logits" || in_info.GetShape()!=input_shape || out_info.GetShape()!=output_shape || in_info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT || out_info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT) throw std::runtime_error("Unexpected model interface");
    auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
    const char* names[]={"image"};const char* outputs[]={"logits"};
    auto run=[&](const fs::path& path,const std::string& tag,bool check){
        auto start=Clock::now();auto image=preprocess(path);
        double prep=std::chrono::duration<double,std::milli>(Clock::now()-start).count();
        auto input=Ort::Value::CreateTensor<float>(memory,image.data.data(),image.data.size(),input_shape.data(),input_shape.size());
        auto infer=[&](){return session.Run(Ort::RunOptions{nullptr},names,&input,1,outputs,1);};
        auto result=infer();auto info=result.at(0).GetTensorTypeAndShapeInfo();
        if(info.GetShape()!=output_shape || info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT) throw std::runtime_error("Bad runtime output");
        const auto* ptr=result[0].GetTensorData<float>();std::vector<float> logits(ptr,ptr+K);
        if(check){verify(image.data,read_reference(art/"reference_input.txt",image.data.size()),2e-6f,0);
            verify(logits,read_reference(art/"reference_logits.txt",K),1e-3f,1e-3f);std::cout<<"Sample preprocessing and PyTorch logit parity: PASSED\n";}
        for(int i=0;i<5;++i) infer();std::vector<double> times;
        for(int i=0;i<20;++i){auto t=Clock::now();auto r=infer();times.push_back(std::chrono::duration<double,std::milli>(Clock::now()-t).count());}
        std::sort(times.begin(),times.end());auto pct=[&](double p){double idx=p*(times.size()-1);size_t lo=size_t(idx),hi=std::min(lo+1,times.size()-1);return times[lo]+(idx-lo)*(times[hi]-times[lo]);};
        auto top=top5(logits);std::cout<<path<<" prep ms: "<<prep<<" inference P50/P95 ms: "<<pct(.5)<<" / "<<pct(.95)<<'\n';
        for(auto [i,p]:top)std::cout<<i<<' '<<labels[i]<<' '<<std::fixed<<std::setprecision(2)<<p*100<<"%\n";
        annotate(image,top,labels,art/("cpp_"+tag+".png"));
        std::ofstream file(art/("cpp_"+tag+"_logits.txt"));file<<std::setprecision(9);for(float v:logits)file<<v<<'\n';if(!file)throw std::runtime_error("Cannot write logits");
    };
    run(root/"data"/"sample.png","sample",true);
    if(const char* custom=std::getenv("VISION_IMAGE");custom&&*custom)run(fs::absolute(custom),"custom",false);
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

#include <onnxruntime_cxx_api.h>
#include <opencv2/core.hpp>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include "postprocess.hpp"
#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <cstdint>
#include <string>
namespace fs=std::filesystem;
using Clock=std::chrono::steady_clock;
using namespace det;
const std::vector<int64_t> input_shape{1,3,S,S},output_shape{1,4+K,N};
struct Image{cv::Mat original;std::vector<float> data;Geometry g;};
Image preprocess(const fs::path& path){
    auto bgr=cv::imread(path.string(),cv::IMREAD_COLOR|cv::IMREAD_IGNORE_ORIENTATION);
    if(bgr.empty())throw std::runtime_error("Cannot decode "+path.string());
    int w=bgr.cols,h=bgr.rows;double r=std::min(double(S)/w,double(S)/h);
    int nw=std::max(1,int(std::floor(w*r+.5))),nh=std::max(1,int(std::floor(h*r+.5))),left=(S-nw)/2,top=(S-nh)/2;
    cv::Mat rgb,resized,canvas;cv::cvtColor(bgr,rgb,cv::COLOR_BGR2RGB);cv::resize(rgb,resized,{nw,nh},0,0,cv::INTER_LINEAR_EXACT);
    cv::copyMakeBorder(resized,canvas,top,S-nh-top,left,S-nw-left,cv::BORDER_CONSTANT,{114,114,114});
    Image im{bgr,std::vector<float>(3*S*S),{w,h,double(nw)/w,double(nh)/h,left,top}};
    for(int c=0;c<3;++c)for(int y=0;y<S;++y)for(int x=0;x<S;++x)im.data[c*S*S+y*S+x]=canvas.at<cv::Vec3b>(y,x)[c]/255.f;
    return im;
}
std::vector<float> read_ref(const fs::path& p,size_t count){
    std::ifstream f(p,std::ios::binary);std::vector<float> v(count);
    if(!f.read(reinterpret_cast<char*>(v.data()),count*sizeof(float))||f.peek()!=EOF)throw std::runtime_error("Invalid reference "+p.string());return v;
}
void verify(const std::vector<float>& a,const std::vector<float>& b,bool input){
    if(a.size()!=b.size())throw std::runtime_error("Reference length mismatch");
    for(size_t i=0;i<a.size();++i){double atol=input?1e-7:i<4*N?.05:2e-4,rtol=input?0:1e-3;
        if(!std::isfinite(a[i])||!std::isfinite(b[i])||std::abs(a[i]-b[i])>atol+rtol*std::abs(b[i]))throw std::runtime_error("Parity mismatch at "+std::to_string(i));}
}
void save(const Image& im,const std::vector<Detection>& ds,const std::vector<std::string>& labels,const fs::path& art,const std::string& tag,const std::vector<float>& raw){
    auto canvas=im.original.clone();std::ofstream csv(art/(tag+".csv"));csv<<"candidate,class_id,score,x1,y1,x2,y2\n"<<std::setprecision(9);
    for(const auto& d:ds){csv<<d.candidate<<','<<d.cls<<','<<d.score;for(auto v:d.box)csv<<','<<v;csv<<'\n';
        int x1=std::min(canvas.cols-1,int(d.box[0]+.5)),y1=std::min(canvas.rows-1,int(d.box[1]+.5)),x2=std::min(canvas.cols-1,int(d.box[2]+.5)),y2=std::min(canvas.rows-1,int(d.box[3]+.5));
        cv::rectangle(canvas,{x1,y1},{x2,y2},{0,200,0},2);std::ostringstream s;s<<labels.at(d.cls)<<' '<<std::fixed<<std::setprecision(2)<<d.score;
        cv::putText(canvas,s.str(),{x1,std::max(15,y1-5)},cv::FONT_HERSHEY_SIMPLEX,.5,{0,200,0},1,cv::LINE_AA);std::cout<<s.str()<<" ["<<d.box[0]<<','<<d.box[1]<<','<<d.box[2]<<','<<d.box[3]<<"]\n";}
    std::ofstream f(art/(tag+"_raw.f32"),std::ios::binary);f.write(reinterpret_cast<const char*>(raw.data()),raw.size()*sizeof(float));
    if(!csv||!f||!cv::imwrite((art/(tag+".png")).string(),canvas))throw std::runtime_error("Cannot save results");
}
int main(int argc,char** argv)try{
    if(argc!=2)throw std::runtime_error("Usage: object_detection_demo MODEL_PATH");
    static_assert(sizeof(float)==4,"FLOAT32 required");uint16_t endian=1;if(*reinterpret_cast<unsigned char*>(&endian)!=1)throw std::runtime_error("Little-endian host required");
    auto model=fs::absolute(argv[1]),root=model.parent_path().parent_path(),art=root/"build"/"detection_artifacts";
    std::ifstream lf(art/"labels.txt");std::vector<std::string> labels;std::string line;while(std::getline(lf,line))labels.push_back(line);if(labels.size()!=K)throw std::runtime_error("Invalid labels; run make generate");
    Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"detection");Ort::SessionOptions opt;opt.SetIntraOpNumThreads(1);Ort::Session session(env,model.c_str(),opt);Ort::AllocatorWithDefaultOptions allocator;
    if(session.GetInputCount()!=1||session.GetOutputCount()!=1)throw std::runtime_error("Wrong port count");
    auto in=session.GetInputNameAllocated(0,allocator),out=session.GetOutputNameAllocated(0,allocator);
    auto it=session.GetInputTypeInfo(0),ot=session.GetOutputTypeInfo(0);auto ii=it.GetTensorTypeAndShapeInfo(),oi=ot.GetTensorTypeAndShapeInfo();
    if(ii.GetShape()!=input_shape||oi.GetShape()!=output_shape||ii.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT||oi.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Wrong model interface");
    const char* names[]={in.get()};const char* outputs[]={out.get()};auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
    auto run=[&](const fs::path& path,const std::string& tag,bool check){
        auto t=Clock::now();auto im=preprocess(path);double prep=std::chrono::duration<double,std::milli>(Clock::now()-t).count();
        auto input=Ort::Value::CreateTensor<float>(memory,im.data.data(),im.data.size(),input_shape.data(),input_shape.size());
        auto infer=[&](){return session.Run(Ort::RunOptions{nullptr},names,&input,1,outputs,1);};
        auto result=infer();auto info=result.at(0).GetTensorTypeAndShapeInfo();if(info.GetShape()!=output_shape||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Invalid runtime output");
        const auto* p=result[0].GetTensorData<float>();std::vector<float> raw(p,p+(4+K)*N);
        if(check){verify(im.data,read_ref(art/"reference_input.f32",im.data.size()),true);verify(raw,read_ref(art/"reference_raw.f32",raw.size()),false);std::cout<<"Sample input and raw PyTorch parity: PASSED\n";}
        for(int i=0;i<3;++i)infer();std::vector<double> times;
        for(int i=0;i<10;++i){t=Clock::now();auto r=infer();times.push_back(std::chrono::duration<double,std::milli>(Clock::now()-t).count());}
        std::sort(times.begin(),times.end());auto pct=[&](double q){double v=q*(times.size()-1);size_t j=size_t(v);return times[j]+(v-j)*(times[std::min(j+1,times.size()-1)]-times[j]);};
        t=Clock::now();auto ds=decode(raw,im.g);double post=std::chrono::duration<double,std::milli>(Clock::now()-t).count();
        std::cout<<path<<": "<<ds.size()<<" detections; preprocess "<<prep<<" ms; inference P50/P95 "<<pct(.5)<<"/"<<pct(.95)<<" ms; postprocess "<<post<<" ms\n";
        save(im,ds,labels,art,tag,raw);
    };
    run(root/"data"/"sample.png","cpp_sample",true);
    if(const char* p=std::getenv("DETECTION_IMAGE");p&&*p)run(fs::absolute(p),"cpp_custom",false);
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

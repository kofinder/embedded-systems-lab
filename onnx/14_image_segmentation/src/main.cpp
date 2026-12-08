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
using namespace seg;
const std::vector<int64_t> input_shape{1,3,S,S},output_shape{1,D,N},proto_shape{1,M,P,P};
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
    for(size_t i=0;i<a.size();++i){double atol=input?1e-7:i<4*N?.05:2e-3,rtol=input?0:1e-3;
        if(!std::isfinite(a[i])||!std::isfinite(b[i])||std::abs(a[i]-b[i])>atol+rtol*std::abs(b[i]))throw std::runtime_error("Parity mismatch at "+std::to_string(i));}
}
void save(const Image& im,const std::vector<Detection>& ds,const std::vector<std::string>& labels,const fs::path& art,const std::string& tag,const std::vector<float>& raw,const std::vector<float>& proto){
    validate_proto(proto); auto canvas=im.original.clone();auto folder=art/(tag+"_masks");fs::create_directories(folder);
    for(const auto& e:fs::directory_iterator(folder))if(e.is_regular_file()&&e.path().filename().string().rfind("mask_",0)==0&&e.path().extension()==".png")fs::remove(e.path());
    std::ofstream csv(art/(tag+".csv"));csv<<"candidate,class_id,score,x1,y1,x2,y2,mask_pixels,mask_file\n"<<std::setprecision(9);
    for(const auto& d:ds){auto pixels=reconstruct(raw,proto,d,im.g);cv::Mat mask(im.g.height,im.g.width,CV_8UC1,pixels.data());
        auto filename="mask_"+std::to_string(d.candidate)+".png";
        if(!cv::imwrite((folder/filename).string(),mask))throw std::runtime_error("Cannot save mask");
        std::array<int,3> color{40+(d.cls*53)%180,60+(d.cls*97)%160,50+(d.cls*31)%180};
        for(int y=0;y<canvas.rows;++y)for(int x=0;x<canvas.cols;++x)if(mask.at<unsigned char>(y,x))for(int c=0;c<3;++c){auto& v=canvas.at<cv::Vec3b>(y,x)[c];v=static_cast<unsigned char>(std::floor(.55*v+.45*color[c]+.5));}
        csv<<d.candidate<<','<<d.cls<<','<<d.score;for(auto v:d.box)csv<<','<<v;csv<<','<<cv::countNonZero(mask)<<','<<filename<<'\n';
    }
    for(const auto& d:ds){int x1=std::min(canvas.cols-1,int(d.box[0]+.5)),y1=std::min(canvas.rows-1,int(d.box[1]+.5)),x2=std::min(canvas.cols-1,int(d.box[2]+.5)),y2=std::min(canvas.rows-1,int(d.box[3]+.5));
        cv::rectangle(canvas,{x1,y1},{x2,y2},{0,200,0},2);std::ostringstream s;s<<labels.at(d.cls)<<' '<<std::fixed<<std::setprecision(2)<<d.score;cv::putText(canvas,s.str(),{x1,std::max(15,y1-5)},cv::FONT_HERSHEY_SIMPLEX,.5,{0,200,0},1,cv::LINE_AA);std::cout<<s.str()<<'\n';}
    auto dump=[&](const std::string& suffix,const std::vector<float>& v){std::ofstream f(art/(tag+suffix),std::ios::binary);f.write(reinterpret_cast<const char*>(v.data()),v.size()*sizeof(float));if(!f)throw std::runtime_error("Cannot save tensor");};
    dump("_raw.f32",raw);dump("_proto.f32",proto);
    if(!csv||!cv::imwrite((art/(tag+".png")).string(),canvas))throw std::runtime_error("Cannot save results");
}
int main(int argc,char** argv)try{
    if(argc!=2)throw std::runtime_error("Usage: image_segmentation_demo MODEL_PATH");
    static_assert(sizeof(float)==4,"FLOAT32 required");uint16_t endian=1;if(*reinterpret_cast<unsigned char*>(&endian)!=1)throw std::runtime_error("Little-endian host required");
    auto model=fs::absolute(argv[1]),root=model.parent_path().parent_path(),art=root/"build"/"segmentation_artifacts";
    std::ifstream lf(art/"labels.txt");std::vector<std::string> labels;std::string line;while(std::getline(lf,line))labels.push_back(line);if(labels.size()!=K)throw std::runtime_error("Invalid labels; run make generate");
    Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"segmentation");Ort::SessionOptions opt;opt.SetIntraOpNumThreads(1);Ort::Session session(env,model.c_str(),opt);Ort::AllocatorWithDefaultOptions allocator;
    if(session.GetInputCount()!=1||session.GetOutputCount()!=2)throw std::runtime_error("Wrong port count");
    auto in=session.GetInputNameAllocated(0,allocator);
    auto it=session.GetInputTypeInfo(0);auto ii=it.GetTensorTypeAndShapeInfo();
    if(ii.GetShape()!=input_shape||ii.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Wrong input");
    int raw_idx=-1,proto_idx=-1;
    for(int i=0;i<2;++i){auto type=session.GetOutputTypeInfo(i);auto info=type.GetTensorTypeAndShapeInfo();if(info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Wrong output type");if(info.GetShape()==output_shape)raw_idx=i;else if(info.GetShape()==proto_shape)proto_idx=i;}
    if(raw_idx<0||proto_idx<0)throw std::runtime_error("Wrong output shapes");
    auto out=session.GetOutputNameAllocated(raw_idx,allocator),pro=session.GetOutputNameAllocated(proto_idx,allocator);
    const char* names[]={in.get()};const char* outputs[]={out.get(),pro.get()};auto memory=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
    auto run=[&](const fs::path& path,const std::string& tag,bool check){
        auto t=Clock::now();auto im=preprocess(path);double prep=std::chrono::duration<double,std::milli>(Clock::now()-t).count();
        auto input=Ort::Value::CreateTensor<float>(memory,im.data.data(),im.data.size(),input_shape.data(),input_shape.size());
        auto infer=[&](){return session.Run(Ort::RunOptions{nullptr},names,&input,1,outputs,2);};
        auto result=infer();auto info=result.at(0).GetTensorTypeAndShapeInfo();if(info.GetShape()!=output_shape||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Invalid runtime output");
        const auto* p=result[0].GetTensorData<float>();std::vector<float> raw(p,p+D*N);
        auto pi=result.at(1).GetTensorTypeAndShapeInfo();if(pi.GetShape()!=proto_shape||pi.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Invalid prototype output");const auto* pp=result[1].GetTensorData<float>();std::vector<float> proto(pp,pp+M*P*P);validate_proto(proto);
        if(check){verify(im.data,read_ref(art/"reference_input.f32",im.data.size()),true);verify(raw,read_ref(art/"reference_raw.f32",raw.size()),false);auto expected=read_ref(art/"reference_proto.f32",proto.size());for(size_t i=0;i<proto.size();++i)if(!std::isfinite(expected[i])||std::abs(proto[i]-expected[i])>2e-3+1e-3*std::abs(expected[i]))throw std::runtime_error("Prototype parity mismatch");std::cout<<"Sample input and both PyTorch outputs parity: PASSED\n";}
        for(int i=0;i<3;++i)infer();std::vector<double> times;
        for(int i=0;i<10;++i){t=Clock::now();auto r=infer();times.push_back(std::chrono::duration<double,std::milli>(Clock::now()-t).count());}
        std::sort(times.begin(),times.end());auto pct=[&](double q){double v=q*(times.size()-1);size_t j=size_t(v);return times[j]+(v-j)*(times[std::min(j+1,times.size()-1)]-times[j]);};
        t=Clock::now();auto ds=decode(raw,im.g);double post=std::chrono::duration<double,std::milli>(Clock::now()-t).count();
        std::cout<<path<<": "<<ds.size()<<" detections; preprocess "<<prep<<" ms; inference P50/P95 "<<pct(.5)<<"/"<<pct(.95)<<" ms; postprocess "<<post<<" ms\n";
        t=Clock::now();save(im,ds,labels,art,tag,raw,proto);std::cout<<"Mask reconstruction + overlay + disk output: "<<std::chrono::duration<double,std::milli>(Clock::now()-t).count()<<" ms\n";
    };
    run(root/"data"/"sample.png","cpp_sample",true);
    if(const char* p=std::getenv("SEGMENTATION_IMAGE");p&&*p)run(fs::absolute(p),"cpp_custom",false);
    return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

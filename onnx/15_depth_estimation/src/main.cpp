#include <onnxruntime_cxx_api.h>
#include <opencv2/opencv.hpp>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <vector>
#include <stdexcept>
namespace fs=std::filesystem;
constexpr int S=518;
void compare(const fs::path& path,const float* data,size_t n,float atol,float rtol){
 std::ifstream f(path,std::ios::binary); if(!f) throw std::runtime_error("Missing reference: "+path.string());
 for(size_t i=0;i<n;++i){float r; if(!f.read(reinterpret_cast<char*>(&r),sizeof r)||!std::isfinite(r)||!std::isfinite(data[i])||std::abs(data[i]-r)>atol+rtol*std::abs(r)) throw std::runtime_error("Parity failure: "+path.string()+" index "+std::to_string(i));}
 if(f.peek()!=EOF) throw std::runtime_error("Reference size mismatch");
}
void run(Ort::Session& session,const fs::path& folder,const fs::path& imagepath,const std::string& tag){
 auto img=cv::imread(imagepath.string()); if(img.empty()) throw std::runtime_error("Cannot read image");
 cv::Mat rgb; cv::cvtColor(img,rgb,cv::COLOR_BGR2RGB); cv::resize(rgb,rgb,cv::Size(S,S),0,0,cv::INTER_CUBIC);
 float mean[]={.485f,.456f,.406f}, sd[]={.229f,.224f,.225f}; std::vector<float> x(3*S*S);
 for(int y=0;y<S;++y)for(int i=0;i<S;++i)for(int c=0;c<3;++c) x[c*S*S+y*S+i]=(rgb.at<cv::Vec3b>(y,i)[c]/255.f-mean[c])/sd[c];
 if(tag=="sample") compare(folder/"reference_input.f32",x.data(),x.size(),1e-5f,1e-5f);
 auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault); int64_t shape[]={1,3,S,S};
 auto input=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),shape,4); const char* names[]={"image"}; const char* outs[]={"depth"};
 std::vector<double> times; std::vector<Ort::Value> result;
 for(int i=0;i<7;++i){auto t=std::chrono::steady_clock::now(); result=session.Run(Ort::RunOptions{nullptr},names,&input,1,outs,1); if(i>=2)times.push_back(std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t).count());}
 auto info=result.at(0).GetTensorTypeAndShapeInfo(); if(info.GetShape()!=std::vector<int64_t>{1,S,S}||info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("Invalid output interface");
 const float* d=result[0].GetTensorData<float>(); for(int i=0;i<S*S;++i)if(!std::isfinite(d[i]))throw std::runtime_error("Nonfinite depth");
 if(tag=="sample")compare(folder/"pytorch_sample.f32",d,S*S,.01f,.002f);
 std::ofstream raw(folder/("cpp_"+tag+".f32"),std::ios::binary); raw.write(reinterpret_cast<const char*>(d),S*S*sizeof(float)); if(!raw)throw std::runtime_error("Write failed");
 cv::Mat depth(S,S,CV_32F,const_cast<float*>(d)), resized,gray,color; cv::resize(depth,resized,img.size(),0,0,cv::INTER_LINEAR); double lo,hi; cv::minMaxLoc(resized,&lo,&hi);
 if(hi==lo)gray=cv::Mat::zeros(img.size(),CV_8U);else resized.convertTo(gray,CV_8U,255/(hi-lo),-lo*255/(hi-lo));
 cv::applyColorMap(gray,color,cv::COLORMAP_TURBO); if(!cv::imwrite((folder/("cpp_"+tag+".png")).string(),color))throw std::runtime_error("Image write failed");
 std::sort(times.begin(),times.end()); std::cout<<tag<<" relative range "<<lo<<" "<<hi<<" median inference ms "<<times[2]<<'\n';
}
int main(int argc,char** argv){try{
 if(argc!=2)throw std::runtime_error("Usage: depth_estimation_demo model.onnx");
 auto path=fs::absolute(argv[1]); auto root=path.parent_path().parent_path(); auto folder=root/"build/depth_artifacts";
 Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"depth"); Ort::SessionOptions opts; opts.SetGraphOptimizationLevel(ORT_ENABLE_ALL); Ort::Session session(env,path.c_str(),opts);
 run(session,folder,root/"data/sample.png","sample"); if(const char* p=std::getenv("DEPTH_IMAGE");p&&*p)run(session,folder,p,"custom"); return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}

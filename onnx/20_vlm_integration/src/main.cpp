#include "similarity.hpp"
#include <iostream>
#include <fstream>
#include <filesystem>
#include <vector>
#include <iomanip>
#include <cstdint>
#include <onnxruntime_cxx_api.h>
namespace fs=std::filesystem;
template<class T> std::vector<T> read(const fs::path&p,size_t n){std::ifstream f(p,std::ios::binary);std::vector<T> v(n);if(!f.read(reinterpret_cast<char*>(v.data()),n*sizeof(T))||f.peek()!=EOF)throw std::runtime_error("bad file: "+p.string());return v;}
int main(int argc,char**argv){try{
 if(argc!=2)throw std::runtime_error("model path required");fs::path model=fs::absolute(argv[1]),art=model.parent_path().parent_path()/"build/vlm_artifacts";
 auto x=read<float>(art/"image.f32",3*224*224);auto ids=read<int64_t>(art/"ids.i64",4*77),mask=read<int64_t>(art/"mask.i64",4*77);
 Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"clip");Ort::SessionOptions opt;opt.SetIntraOpNumThreads(1);Ort::Session vision(env,model.c_str(),opt),text(env,(model.parent_path()/"text_encoder.onnx").c_str(),opt);
 auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);std::array<int64_t,4> xs{1,3,224,224};std::array<int64_t,2> ts{4,77};
 auto vx=Ort::Value::CreateTensor<float>(mem,x.data(),x.size(),xs.data(),xs.size());std::array<Ort::Value,2> tx{Ort::Value::CreateTensor<int64_t>(mem,ids.data(),ids.size(),ts.data(),ts.size()),Ort::Value::CreateTensor<int64_t>(mem,mask.data(),mask.size(),ts.data(),ts.size())};
 const char* vn[]={"pixel_values"};const char* tn[]={"input_ids","attention_mask"};const char* out[]={"embedding"};
 auto a=vision.Run(Ort::RunOptions{nullptr},vn,&vx,1,out,1);auto b=text.Run(Ort::RunOptions{nullptr},tn,tx.data(),2,out,1);
 auto check=[](Ort::Value&v,std::vector<int64_t>s){auto i=v.GetTensorTypeAndShapeInfo();if(i.GetShape()!=s||i.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT)throw std::runtime_error("output contract");};check(a[0],{1,512});check(b[0],{4,512});
 Emb im;std::copy_n(a[0].GetTensorData<float>(),512,im.begin());std::array<double,4> c{};std::ofstream ai(art/"cpp_image.txt"),bt(art/"cpp_text.txt");ai<<std::setprecision(9);bt<<std::setprecision(9);for(float v:im)ai<<v<<' ';ai<<'\n';
 for(size_t j=0;j<4;++j){Emb e;std::copy_n(b[0].GetTensorData<float>()+j*512,512,e.begin());c[j]=cosine(im,e);for(float v:e)bt<<v<<' ';bt<<'\n';}
 double scale;std::ifstream sf(art/"scale.txt");if(!(sf>>scale))throw std::runtime_error("scale missing");auto p=probabilities(c,scale);std::ifstream labels(art/"prompts.txt");std::ofstream f(art/"cpp_scores.txt");f<<std::setprecision(17);for(size_t i=0;i<4;++i){std::string label;if(!std::getline(labels,label))throw std::runtime_error("prompt missing");std::cout<<label<<": "<<c[i]<<" "<<p[i]<<'\n';f<<c[i]<<' '<<p[i]<<'\n';}return 0;
 }catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}

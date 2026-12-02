#include <onnxruntime_cxx_api.h>
#include <algorithm>
#include <array>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using Row=std::array<int,194>;
const std::array<const char*,12> vocab={"<bos>","<eos>","color","shape","position","red","green","blue","square","cross","left","right"};
std::vector<Row> read_rows(const std::filesystem::path& path){
    std::ifstream f(path); if(!f) throw std::runtime_error("Missing test.txt; run make generate");
    std::vector<Row> rows; std::string line;
    while(std::getline(f,line)){
        std::istringstream s(line); Row r{}; for(auto& v:r) if(!(s>>v)) throw std::runtime_error("Invalid row");
        std::string extra; if(s>>extra || r[0]<2 || r[0]>4 || r[1]<5 || r[1]>=12) throw std::runtime_error("Invalid row");
        for(size_t j=2;j<r.size();++j) if(r[j]<0||r[j]>255) throw std::runtime_error("Invalid RGB");
        rows.push_back(r);
    }
    if(rows.empty()) throw std::runtime_error("Empty dataset"); return rows;
}
struct Result{int a,b; std::array<float,12> first,second;};
Result predict(Ort::Session& session,const Row& row){
    auto mem=Ort::MemoryInfo::CreateCpu(OrtArenaAllocator,OrtMemTypeDefault);
    std::array<float,192> image{}; for(size_t i=0;i<image.size();++i) image[i]=row[i+2]/255.f;
    std::array<int64_t,4> ish{1,8,8,3}; std::array<int64_t,1> qsh{1},q{row[0]};
    std::array<int64_t,2> psh{1,2};
    const char* names[]={"image","question","prefix"}; const char* outputs[]={"logits"};
    auto step=[&](int64_t next,size_t position){
        std::array<int64_t,2> prefix{0,next};
        std::array<Ort::Value,3> in={Ort::Value::CreateTensor<float>(mem,image.data(),image.size(),ish.data(),ish.size()),Ort::Value::CreateTensor<int64_t>(mem,q.data(),q.size(),qsh.data(),qsh.size()),Ort::Value::CreateTensor<int64_t>(mem,prefix.data(),prefix.size(),psh.data(),psh.size())};
        auto out=session.Run(Ort::RunOptions{nullptr},names,in.data(),in.size(),outputs,1);
        auto info=out.at(0).GetTensorTypeAndShapeInfo();
        if(info.GetShape()!=std::vector<int64_t>{1,2,12} || info.GetElementType()!=ONNX_TENSOR_ELEMENT_DATA_TYPE_FLOAT) throw std::runtime_error("Unexpected logits contract");
        const float* ptr=out[0].GetTensorData<float>()+position*12;
        std::array<float,12> v{}; std::copy_n(ptr,12,v.begin()); return v;
    };
    auto first=step(0,0); int a=std::max_element(first.begin(),first.end())-first.begin();
    auto second=step(a,1); int b=std::max_element(second.begin(),second.end())-second.begin();
    return {a,b,first,second};
}
int main(int argc,char** argv){try{
    if(argc<2 || argc>3 || (argc==3 && std::string(argv[2])!="--eval")) throw std::runtime_error("Usage: tiny_vlm_demo model.onnx [--eval]");
    std::filesystem::path model(argv[1]); auto rows=read_rows(model.parent_path()/"test.txt");
    Ort::Env env(ORT_LOGGING_LEVEL_WARNING,"tiny_vlm"); Ort::SessionOptions opts; opts.SetIntraOpNumThreads(1); opts.SetInterOpNumThreads(1); Ort::Session session(env,model.c_str(),opts);
    std::cout<<std::setprecision(9);
    if(argc==3){for(const auto& row:rows){auto r=predict(session,row); std::cout<<r.a<<' '<<r.b; for(float v:r.first) std::cout<<' '<<v; for(float v:r.second) std::cout<<' '<<v; std::cout<<'\n';} return 0;}
    const char* s=std::getenv("SAMPLE"); std::string sample=s&&*s?s:"0"; size_t used=0; long i=std::stol(sample,&used); if(used!=sample.size()||i<0||static_cast<size_t>(i)>=rows.size()) throw std::runtime_error("SAMPLE out of range");
    auto row=rows.at(i); const char* p=std::getenv("PROMPT"); if(p&&*p){std::string prompt=p; if(prompt=="color")row[0]=2;else if(prompt=="shape")row[0]=3;else if(prompt=="position")row[0]=4;else throw std::runtime_error("Invalid PROMPT");}
    auto r=predict(session,row); std::cout<<"C++ ORT: "<<vocab[row[0]]<<" -> "<<vocab[r.a]<<' '<<vocab[r.b]<<"\nlogits1:"; for(float v:r.first)std::cout<<' '<<v;std::cout<<"\nlogits2:";for(float v:r.second)std::cout<<' '<<v;std::cout<<'\n'; return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}

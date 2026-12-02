#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <unistd.h>
namespace fs=std::filesystem;
std::string env(const char* key, std::string fallback="") {
    const char* value=std::getenv(key); return value&&*value?value:fallback;
}
std::vector<std::string> command(std::string cli,std::string image,std::string prompt,std::string model,std::string mmproj){
    std::vector<std::string> args{cli};
    if(model.empty()!=mmproj.empty())throw std::runtime_error("Set both VLM_MODEL and VLM_MMPROJ, or neither");
    if(model.empty())args.insert(args.end(),{"-hf","ggml-org/SmolVLM-256M-Instruct-GGUF:Q8_0"});
    else args.insert(args.end(),{"-m",model,"--mmproj",mmproj});
    args.insert(args.end(),{"--image",image,"-p",prompt,"-n","64","--temp","0","-ngl","0"});
    return args;
}
int main(int argc,char** argv){
    try{
        if(argc==2&&std::string(argv[1])=="--self-test"){
            auto a=command("cli","a b.png","what?","","");
            auto b=command("cli","a.png","what?","model.gguf","proj.gguf");
            if(a.at(1)!="-hf"||a.at(4)!="a b.png"||b.at(1)!="-m"||b.at(4)!="proj.gguf")return 1;
            std::cout<<"Argument construction OK\n";return 0;
        }
        if(argc!=2)throw std::runtime_error("usage: vlm_inference_demo fixture.txt");
        fs::path config=argv[1];std::ifstream in(config);std::string image,prompt;
        if(!std::getline(in,image)||!std::getline(in,prompt))throw std::runtime_error("invalid fixture; run make generate");
        image=env("VLM_IMAGE",(config.parent_path()/image).string());prompt=env("PROMPT",prompt);
        if(!fs::is_regular_file(image))throw std::runtime_error("image not found: "+image);
        std::string cli=env("LLAMA_MTMD_CLI",env("LLAMA_CPP_ROOT","../../third_party/llama.cpp")+"/build/bin/llama-mtmd-cli");
        auto model=env("VLM_MODEL"), mmproj=env("VLM_MMPROJ");
        if(model.empty() && mmproj.empty()) {
            auto folder=config.parent_path()/"pretrained"/"cpp";
            auto m=folder/"SmolVLM-256M-Instruct-Q8_0.gguf";
            auto p=folder/"mmproj-SmolVLM-256M-Instruct-Q8_0.gguf";
            if(fs::is_regular_file(m) && fs::is_regular_file(p)){model=m.string();mmproj=p.string();}
        }
        auto args=command(cli,image,prompt,model,mmproj);
        std::vector<char*> native;for(auto& s:args)native.push_back(s.data());native.push_back(nullptr);
        // Replace this process with the native C++ runtime. No shell parsing.
        execvp(native[0],native.data());
        throw std::runtime_error("Cannot launch "+cli+"; build llama-mtmd-cli or set LLAMA_MTMD_CLI");
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

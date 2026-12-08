#include "lab.hpp"
int main(int argc,char** argv) try {
    lab::Model model(argc>1?argv[1]:"models/linear.onnx");
    float x=argc>2?std::stof(argv[2]):5.0f;
    std::vector<float> data{x};
    auto result=model.run(data,{1});
    lab::near(result.data.at(0),2*x+3,1e-4f);
    std::cout<<"Runtime: "<<OrtGetApiBase()->GetVersionString()<<"\nInput: "<<x
             <<"\nOutput: "<<result.data[0]<<"\nInference: SUCCESS\n";
    return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

#include "lab.hpp"
int main(int argc,char** argv) try {
    lab::Model m(argc>1?argv[1]:"models/operators.onnx");
    std::cout<<m.input_name()<<" ";lab::shape_print(m.input_shape());std::cout<<" -> ";
    std::cout<<m.output_name()<<" ";lab::shape_print(m.output_shape());std::cout<<'\n';
    std::vector<float> x{2,1};auto y=m.run(x,{1,2});
    lab::near(y.data.at(0),6);lab::near(y.data.at(1),0);
    std::cout<<"MatMul + Add + Relu: "<<y.data[0]<<", "<<y.data[1]<<"\nPASS\n";return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

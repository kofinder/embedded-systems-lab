#include "lab.hpp"
#include <fstream>
std::vector<float> load(const char* path){
    std::ifstream f(path);lab::require(bool(f),std::string("Cannot open ")+path);
    std::vector<float> v;float n;while(f>>n){lab::require(std::isfinite(n),"Nonfinite file value");v.push_back(n);}
    lab::require(f.eof()&&!v.empty(),"Invalid numeric file");return v;
}
int main(int argc,char** argv) try {
    lab::require(argc==4,"Usage: policy_check MODEL OBS.txt EXPECTED.txt");
    lab::Model m(argv[1]);auto obs=load(argv[2]),expected=load(argv[3]);
    std::cout<<m.input_name()<<' ';lab::shape_print(m.input_shape());std::cout<<" -> "<<m.output_name()<<' ';lab::shape_print(m.output_shape());std::cout<<'\n';
    auto y=m.run(obs,{1,static_cast<int64_t>(obs.size())});
    lab::require(y.shape==std::vector<int64_t>{1,static_cast<int64_t>(expected.size())},"Action shape mismatch");
    for(size_t i=0;i<expected.size();++i){lab::near(y.data[i],expected[i],1e-4f+1e-4f*std::abs(expected[i]));std::cout<<"Action["<<i<<"]="<<y.data[i]<<'\n';}
    std::cout<<"PASS: offline policy parity; no actuator output\n";return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

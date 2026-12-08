#include "pipeline.hpp"
#ifndef REFERENCE_ONLY
#include "engine.hpp"
#endif
#include <iostream>
int main(int argc,char** argv){try{std::vector<uint8_t> data(3072);for(size_t i=0;i<data.size();i+=3){data[i]=0;data[i+1]=128;data[i+2]=255;}auto x=preprocess(data,32,32,96,"bgr8");auto expected=reference(x);
#ifdef REFERENCE_ONLY
(void)argc;(void)argv;auto y=expected;
#else
if(argc!=2)throw std::runtime_error("Supply model path");Engine engine(argv[1]);auto y=engine.run(x);
#endif
for(int i=0;i<3;++i){if(std::abs(y[i]-expected[i])>1e-5)throw std::runtime_error("Mismatch");std::cout<<y[i]<<' ';}std::cout<<'\n';return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}

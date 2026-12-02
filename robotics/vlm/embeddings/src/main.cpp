#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],12);
        Vec y; for(int i=0;i<2;++i){double id=x[6+i]; if(id<0||id>=3||std::floor(id)!=id)throw std::runtime_error("bad token id"); for(int k=0;k<2;++k)y.push_back(x[2*int(id)+k]+x[8+2*i+k]);} emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

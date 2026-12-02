#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],16);
        Vec y;int t=0;for(int step=0;step<6;++step){auto start=x.begin()+4*t;t=int(std::max_element(start,start+4)-start);y.push_back(t);if(t==3)break;}emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

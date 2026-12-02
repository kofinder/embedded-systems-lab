#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],6);
        Vec y; for(int c=0;c<3;++c) for(int p=0;p<2;++p)y.push_back(x[3*p+c]/255.0); emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

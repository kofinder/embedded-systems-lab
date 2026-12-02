#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],16);
        Vec y; for(int r=0;r<4;r+=2) for(int c=0;c<4;c+=2) for(int i=0;i<2;++i)for(int j=0;j<2;++j)y.push_back(x[(r+i)*4+c+j]); emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

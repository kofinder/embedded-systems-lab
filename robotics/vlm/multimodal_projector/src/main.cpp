#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],16);
        Vec y;for(int i=0;i<2;++i)for(int j=0;j<3;++j)y.push_back(x[2*i]*x[4+j]+x[2*i+1]*x[7+j]+x[10+j]); y.insert(y.end(),x.begin()+13,x.end());emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

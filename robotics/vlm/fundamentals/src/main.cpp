#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],6);
        Vec y; for(int j=2;j<6;j+=2) y.push_back((x[0]*x[j]+x[1]*x[j+1])/(std::hypot(x[0],x[1])*std::hypot(x[j],x[j+1]))); emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

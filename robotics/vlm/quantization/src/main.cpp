#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],5);
        double m=0;for(double v:x)m=std::max(m,std::abs(v));double s=m?m/127:1;Vec y{s},q;for(double v:x)q.push_back(std::clamp(std::nearbyint(v/s),-127.0,127.0));y.insert(y.end(),q.begin(),q.end());for(double v:q)y.push_back(v*s);emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

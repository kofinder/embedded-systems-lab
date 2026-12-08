#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [x,y,tx,ty,b,h]=as_array<6>(a);check(std::all_of(a.begin(),a.begin()+4,unit)&&b>0&&h>=1&&h<=100&&h==std::floor(h),"invalid horizon");Vec out;for(int i=0;i<h;++i){double dx=clip(tx-x,b),dy=clip(ty-y,b);out.insert(out.end(),{dx,dy});x+=dx;y+=dy;}return out;
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

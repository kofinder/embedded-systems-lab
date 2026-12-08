#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [x,y,tx,ty,k,b]=as_array<6>(a);check(std::all_of(a.begin(),a.begin()+4,unit)&&k>=0&&b>0,"invalid policy inputs");
    return {clip(k*(tx-x),b),clip(k*(ty-y),b),clip(-k*x+k*tx,b),clip(-k*y+k*ty,b)};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

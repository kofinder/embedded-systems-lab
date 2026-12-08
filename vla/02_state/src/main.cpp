#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [x,y,vx,vy,dt]=as_array<5>(a);
    check(x>=0&&x<=1&&y>=0&&y<=1&&dt>0,"invalid state or timestep");
    return {x,y,vx,vy,x+vx*dt,y+vy*dt};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

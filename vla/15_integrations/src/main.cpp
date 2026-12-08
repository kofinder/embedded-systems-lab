#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [rx,ry,bx,by,cmd,x,y,b,n]=as_array<9>(a);check(std::all_of(a.begin(),a.begin()+4,[](double z){return z>=0&&z<=7&&z==std::floor(z);})&&(cmd==1||cmd==2)&&unit(x)&&unit(y)&&b>0&&b<=1./7+1e-9&&n>=0&&n<=100&&n==std::floor(n),"invalid scene or task");int steps=0;while(true){auto o=vla::observe(vla::scene(int(rx),int(ry),int(bx),int(by)),cmd==1?"pick red":"pick blue",{float(x),float(y)});auto z=vla::fuse(o);double dx=z[0]-x,dy=z[1]-y;if(std::max(std::abs(dx),std::abs(dy))<=1e-6)return {x,y,double(steps),1};if(steps>=n)return {x,y,double(steps),0};x+=clip(dx,b);y+=clip(dy,b);++steps;}
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

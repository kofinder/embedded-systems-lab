#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [x,y,tx,ty,b,n,tol]=as_array<7>(a);check(std::all_of(a.begin(),a.begin()+4,unit)&&b>0&&n>=0&&n<=100&&n==std::floor(n)&&tol>0&&tol<=.1,"invalid loop configuration");int steps=0;while(std::max(std::abs(tx-x),std::abs(ty-y))>tol&&steps<n){x+=clip(tx-x,b);y+=clip(ty-y,b);check(unit(x)&&unit(y),"state out of bounds");++steps;}return {x,y,double(steps),double(std::max(std::abs(tx-x),std::abs(ty-y))<=tol)};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

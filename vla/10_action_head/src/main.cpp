#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [tx,ty,x,y,k]=as_array<5>(a);check(std::all_of(a.begin(),a.begin()+4,unit)&&k>=0,"invalid head inputs");return {k*tx-k*x,k*ty-k*y};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

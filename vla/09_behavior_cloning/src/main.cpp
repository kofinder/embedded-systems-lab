#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [w,lr,x1,y1,x2,y2,xv,yv]=as_array<8>(a);check(lr>0&&lr<=1,"invalid learning rate");double loss=(std::pow(w*x1-y1,2)+std::pow(w*x2-y2,2))/2;w-=lr*((w*x1-y1)*x1+(w*x2-y2)*x2);return {w,w*xv,loss,std::pow(w*xv-yv,2)};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

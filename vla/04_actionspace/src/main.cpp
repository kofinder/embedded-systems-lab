#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    auto [x,y,bx,by]=as_array<4>(a);
    check(bx>0&&by>0,"invalid bounds");
    auto direction=[](double x,double y){return x==0&&y==0?0.:std::abs(x)>=std::abs(y)?(x>0?1.:2.):(y>0?4.:3.);};
    double u=clip(x,bx),v=clip(y,by);return {u,v,direction(x,y),direction(u,v)};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

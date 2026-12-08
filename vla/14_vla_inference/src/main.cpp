#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    check(std::all_of(a.begin(),a.end(),[](double x){return x>=-1&&x<=1;}),"normalized action outside bounds");Vec out;for(int i=0;i<6;++i)out.push_back(a[i]*.1);out.push_back(a[6]>0?1.:0.);return out;
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

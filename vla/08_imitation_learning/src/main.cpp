#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    check(!a.empty()&&a[0]>=1&&a[0]<=10000&&a[0]==std::floor(a[0])&&a.size()==2+2*size_t(a[0]),"invalid demonstrations");double d=0,s=0,m=0;for(size_t i=1;i+1<a.size()-1;i+=2){d+=a[i]*a[i];s+=a[i]*a[i+1];}check(d>1e-12,"unidentifiable weight");double w=s/d;for(size_t i=1;i+1<a.size()-1;i+=2)m+=std::pow(w*a[i]-a[i+1],2);return {w,w*a.back(),m/a[0]};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

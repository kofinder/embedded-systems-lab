#include "numeric_lab.hpp"
using namespace numeric;

Vec compute(const Vec& a){
    check(!a.empty()&&a[0]>=1&&a[0]<=10000&&a[0]==std::floor(a[0])&&a.size()==1+5*size_t(a[0]),"invalid record count");
    std::array<int,2> counts{};std::array<std::array<double,2>,2> sums{};
    for(size_t i=1;i<a.size();i+=5){double e=a[i];check(e>=0&&e<=1e9&&e==std::floor(e)&&std::all_of(a.begin()+i+1,a.begin()+i+5,unit),"invalid record");int g=static_cast<int>(e)%2;++counts[g];sums[g][0]+=a[i+3]-a[i+1];sums[g][1]+=a[i+4]-a[i+2];}check(counts[0]&&counts[1],"empty split");return {double(counts[0]),double(counts[1]),sums[0][0]/counts[0],sums[0][1]/counts[0],sums[1][0]/counts[1],sums[1][1]/counts[1]};
}
int main(int argc,char** argv){try{check(argc==2,"Usage: demo FIXTURE");print(compute(read(argv[1])));return 0;}catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}

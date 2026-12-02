#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        auto x=read_values(argv[1],4);
        auto norm=[](Vec a){for(int i=0;i<2;++i){double m=(a[2*i]+a[2*i+1])/2; double d=a[2*i]-m; double s=std::sqrt(d*d+1e-5); a[2*i]=d/s;a[2*i+1]=-d/s;}return a;}; auto att=attention(norm(x)); Vec h=x;for(int i=0;i<4;++i)h[i]+=att[i]; auto n=norm(h); for(int i=0;i<4;++i)h[i]+=std::max(n[i],0.0);emit(h);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

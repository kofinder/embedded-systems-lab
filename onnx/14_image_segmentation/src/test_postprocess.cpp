#include "postprocess.hpp"
#include <iostream>
#include <limits>
#include <numeric>
using namespace seg;
void require(bool b){if(!b)throw std::runtime_error("Test failed");}
int main(){
    std::vector<float> raw(D*N),p(M*P*P);
    Geometry g{8,4,80,80,0,160};
    for(int j=0;j<3;++j){raw[j]=320;raw[N+j]=320;raw[2*N+j]=640;raw[3*N+j]=320;raw[(4+(j==2))*N+j]=.9f-.1f*j;}
    raw[84*N]=1;raw[84*N+2]=-1;raw[85*N]=-12;
    for(int y=0;y<P;++y)for(int x=0;x<P;++x)p[y*P+x]=x<80?-1.f:1.f;
    auto d=decode(raw,g);require(d.size()==2&&d[0].candidate==0&&d[1].candidate==2);require(d[0].box==Box{0,0,8,4});validate_proto(p);
    auto a=reconstruct(raw,p,d[0],g),b=reconstruct(raw,p,d[1],g);
    for(int y=0;y<4;++y)for(int x=0;x<8;++x){require(a[y*8+x]==(x>=4?255:0));require(b[y*8+x]==(x<4?255:0));}
    std::fill(p.begin(),p.begin()+P*P,1.f);auto cropped=d[0];cropped.box={2,1,6,3};auto c=reconstruct(raw,p,cropped,g);require(std::count(c.begin(),c.end(),255)==8);
    std::fill(p.begin(),p.end(),0.f);c=reconstruct(raw,p,d[0],g);require(std::count(c.begin(),c.end(),255)==0);
    p[0]=std::numeric_limits<float>::infinity();bool rejected=false;try{validate_proto(p);}catch(const std::runtime_error&){rejected=true;}require(rejected);
    raw[0]=std::numeric_limits<float>::quiet_NaN();rejected=false;try{decode(raw,g);}catch(const std::runtime_error&){rejected=true;}require(rejected);
    std::cout<<"Segmentation postprocessing tests PASSED (NMS, geometry, complementary masks, crop, zero and invalid values)\n";
}

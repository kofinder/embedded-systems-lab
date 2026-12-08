#include "postprocess.hpp"
#include <iostream>
using namespace det;
void require(bool condition){if(!condition)throw std::runtime_error("Test failed");}
int main(){
    require(std::abs(iou({0,0,100,100},{20,20,120,120})-6400./13600.)<1e-12);
    require(iou({0,0,1,1},{2,2,3,3})==0);
    std::vector<float> raw((4+K)*N);
    auto put=[&](int j,int c,float score,float x,float y,float w,float h){raw[j]=x;raw[N+j]=y;raw[2*N+j]=w;raw[3*N+j]=h;raw[(4+c)*N+j]=score;};
    put(0,0,.9f,100,200,100,100);put(1,0,.8f,105,205,100,100);put(2,1,.7f,100,200,100,100);put(3,0,.2f,400,400,100,100);put(4,0,.95f,200,30,20,20);
    auto ds=decode(raw,{640,320,1,1,0,160});
    require(ds.size()==2&&ds[0].candidate==0&&ds[1].candidate==2&&ds[0].box==Box{50,0,150,90});
    require(decode(raw,{640,320,1,1,0,160},.85).size()==1);
    raw[0]=NAN;bool rejected=false;try{decode(raw,{640,320,1,1,0,160});}catch(const std::runtime_error&){rejected=true;}require(rejected);
    std::cout<<"C++ IoU, NMS, remap, confidence and invalid-output checks PASSED\n";
}

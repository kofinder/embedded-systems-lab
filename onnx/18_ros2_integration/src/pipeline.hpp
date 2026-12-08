#pragma once
#include <vector>
#include <array>
#include <string>
#include <stdexcept>
#include <cmath>
#include <cstdint>
inline std::vector<float> preprocess(const std::vector<uint8_t>& data, size_t h,size_t w,size_t step,const std::string& enc){
 if(h!=32||w!=32||step<96||step>data.size()||data.size()/step!=h||data.size()%step|| (enc!="rgb8"&&enc!="bgr8")) throw std::runtime_error("Invalid image contract");
 std::vector<float> x(3072); for(size_t c=0;c<3;++c) for(size_t y=0;y<h;++y) for(size_t u=0;u<w;++u) x[c*1024+y*32+u]=data[y*step+u*3+(enc=="bgr8"?2-c:c)]/255.f; return x;
}
inline std::array<float,3> reference(const std::vector<float>& x){ if(x.size()!=3072) throw std::runtime_error("Invalid tensor"); std::array<float,3> y{}; for(int c=0;c<3;++c){double sum=0;for(int i=0;i<1024;++i)sum+=x[c*1024+i];y[c]=sum/1024;}return y; }

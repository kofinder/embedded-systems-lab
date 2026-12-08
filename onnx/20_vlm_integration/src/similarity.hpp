#pragma once
#include <array>
#include <cmath>
#include <algorithm>
#include <stdexcept>
using Emb=std::array<float,512>;
inline double cosine(const Emb&a,const Emb&b){double aa=0,bb=0,ab=0;for(size_t i=0;i<a.size();++i){double x=a[i],y=b[i];if(!std::isfinite(x)||!std::isfinite(y))throw std::runtime_error("nonfinite embedding");aa+=x*x;bb+=y*y;ab+=x*y;}if(aa==0||bb==0)throw std::runtime_error("zero norm");return ab/std::sqrt(aa*bb);}
inline std::array<double,4> probabilities(std::array<double,4> c,double scale){if(!std::isfinite(scale)||scale<=0)throw std::runtime_error("invalid scale");double mx=*std::max_element(c.begin(),c.end()),sum=0;for(auto&v:c){if(!std::isfinite(v))throw std::runtime_error("invalid cosine");v=std::exp((v-mx)*scale);sum+=v;}for(auto&v:c)v/=sum;return c;}

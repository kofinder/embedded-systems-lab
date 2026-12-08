#pragma once
#include <array>
#include <cmath>
#include <algorithm>
#include <stdexcept>
struct Observation {std::array<float,42> image{};std::array<float,2> language{},state{};};
inline Observation observe(int red,int blue,int instruction,double q,double v){
 if(red<0||red>=21||blue<0||blue>=21||red==blue||instruction<0||instruction>1||!std::isfinite(q)||!std::isfinite(v)||std::abs(q)>1.6||std::abs(v)>20)throw std::runtime_error("invalid observation");
 Observation x;x.image[red]=1;x.image[21+blue]=1;x.language[instruction]=1;x.state={float(q),float(v)};return x;
}
inline float decode(float a){if(!std::isfinite(a)||std::abs(a)>1.00001f)throw std::runtime_error("invalid action");return 2*std::clamp(a,-1.f,1.f);}

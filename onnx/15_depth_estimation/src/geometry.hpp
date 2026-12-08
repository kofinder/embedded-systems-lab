#pragma once
#include <array>
#include <cmath>
#include <stdexcept>
inline std::array<double,3> project_metric(double u,double v,double z,double fx,double fy,double cx,double cy){
    for(double a:{u,v,z,fx,fy,cx,cy}) if(!std::isfinite(a)) throw std::invalid_argument("nonfinite geometry");
    if(z<=0 || fx<=0 || fy<=0) throw std::invalid_argument("invalid depth or focal length");
    return {(u-cx)*z/fx,(v-cy)*z/fy,z};
}

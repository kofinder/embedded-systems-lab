#pragma once
#include <array>
#include <algorithm>
#include <cmath>
#include <stdexcept>
inline std::array<float,3> observation(double q,double v,double target){
 if(!std::isfinite(q)||!std::isfinite(v)||!std::isfinite(target)||std::abs(q)>1.6||std::abs(target)>1) throw std::runtime_error("Invalid observation");
 std::array<float,3> x{float(q),float(v),float(target)}; for(float a:x) if(!std::isfinite(a)) throw std::runtime_error("Invalid float"); return x;
}
inline float validate_action(float a){if(!std::isfinite(a)) throw std::runtime_error("Invalid action");return std::clamp(a,-2.f,2.f);}
inline float reference(const std::array<float,3>& x){return validate_action(-4*x[0]-x[1]+4*x[2]);}

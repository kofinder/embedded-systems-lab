#include "policy.hpp"
#include <iostream>
#include <limits>
int main(){if(reference(observation(0,0,.7))!=2||reference(observation(.5,0,.5))!=0||reference(observation(.5,1,.5))!=-1||validate_action(-4)!=-2)return 1;try{validate_action(std::numeric_limits<float>::quiet_NaN());return 1;}catch(const std::runtime_error&){}std::cout<<"Policy reference tests passed\n";}

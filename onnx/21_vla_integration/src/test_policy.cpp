#include "policy.hpp"
#include <cassert>
#include <iostream>
int main(){auto x=observe(3,17,0,0,0);assert(x.image[3]==1&&x.image[38]==1&&x.language[0]==1);assert(decode(.5f)==1);bool rejected=false;try{decode(2);}catch(...){rejected=true;}assert(rejected);std::cout<<"C++ observation and action tests passed\n";}

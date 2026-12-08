#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
int quant(double x,double s,int bits){return static_cast<int>(std::clamp(std::nearbyint(x/s),double(-(1<<(bits-1))),double((1<<(bits-1))-1)));}
void check(bool b){if(!b)throw std::runtime_error("test failed");}
int main(){check(quant(.5,1,8)==0);check(quant(1.5,1,8)==2);check(quant(-200,1,8)==-128);check(quant(200,1,8)==127);for(int a=-8;a<=7;a++)for(int b=-8;b<=7;b++){uint8_t p=(a&15)|((b&15)<<4);int l=p&15,h=p>>4;check((l>=8?l-16:l)==a);check((h>=8?h-16:h)==b);}std::cout<<"Quantization arithmetic tests passed\n";}

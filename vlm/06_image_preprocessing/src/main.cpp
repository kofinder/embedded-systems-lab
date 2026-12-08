#include "fundamentals.hpp"
int main(){
Vec x{255,0,0,0,255,0,0,0,255,255,255,255},y; for(int c=0;c<3;++c)for(int i=0;i<4;++i)for(int j=0;j<4;++j)y.push_back(x[((i/2)*2+j/2)*3+c]/255); emit(y);
}

#include "fundamentals.hpp"
int main(){
Mat x{{1,0},{0,2},{1,1}},t{{1,1}};auto y=att(x,x,x,true).back(),z=att(t,t,t,true).back();y.insert(y.end(),z.begin(),z.end());emit(y);
}

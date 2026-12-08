#include "fundamentals.hpp"
int main(){
Mat rgb{{255,0,0},{0,255,0},{0,0,255},{255,255,255}}; Vec y; for(auto p:rgb)y.push_back(dot(p,{.299,.587,.114})); emit(y);
}

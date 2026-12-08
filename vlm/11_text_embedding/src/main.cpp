#include "fundamentals.hpp"
int main(){
Mat e{{0,0},{1,2},{3,4}};std::vector<int> ids{2,1,2};Vec y;for(size_t p=0;p<ids.size();++p){y.push_back(e[ids[p]][0]+std::sin(p));y.push_back(e[ids[p]][1]+std::cos(p));}emit(y);
}

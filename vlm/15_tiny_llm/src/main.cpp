#include "fundamentals.hpp"
int main(){
Mat e{{1,0,0},{0,1,0},{0,0,1}},w{{0,2,1},{1,0,2},{2,1,0}};std::vector<int> ids{0};for(int s=0;s<3;++s){Mat x;for(int t:ids)x.push_back(e[t]);auto z=mm({block(x,true).back()},w)[0];ids.push_back(std::max_element(z.begin(),z.end())-z.begin());}emit(Vec(ids.begin(),ids.end()));
}

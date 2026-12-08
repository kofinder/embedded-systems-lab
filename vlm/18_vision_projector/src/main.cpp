#include "fundamentals.hpp"
int main(){
auto z=mm({{1,2},{3,4}},{{1,0,1},{0,1,-1}});Vec y;for(auto row:z)for(int j=0;j<3;++j)y.push_back(row[j]+.1*(j+1));emit(y);
}

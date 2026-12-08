#include "fundamentals.hpp"
int main(){
Mat z=mm({{1,0,2,1},{0,1,1,2}},{{1,0,0},{0,1,0},{0,0,1},{1,1,0}}),x{{0,1,0}};for(size_t i=0;i<z.size();++i){for(size_t j=0;j<3;++j)z[i][j]+=.1*(i+1)*(j+1);x.push_back(z[i]);}emit(mm({block(x)[0]},{{1,0},{0,1},{1,-1}})[0]);
}

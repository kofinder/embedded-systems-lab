#include "fundamentals.hpp"
int main(){
Mat x{{1,2,3},{4,5,6},{7,8,9}},k{{1,0},{0,-1}}; Vec y; for(int i=0;i<2;++i)for(int j=0;j<2;++j){double s=0;for(int u=0;u<2;++u)for(int v=0;v<2;++v)s+=x[i+u][j+v]*k[u][v];y.push_back(s);} y.push_back(*std::max_element(y.begin(),y.end())); emit(y);
}

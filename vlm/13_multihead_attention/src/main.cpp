#include "fundamentals.hpp"
int main(){
Mat x{{1,2},{3,4},{5,6}};std::vector<Mat> h;for(int j=0;j<2;++j){Mat a;for(auto p:x)a.push_back({p[j]});h.push_back(att(a,a,a,true));}Vec y;for(int i=0;i<3;++i)for(int j=0;j<2;++j)y.push_back(h[j][i][0]);emit(y);
}

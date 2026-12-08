#include "fundamentals.hpp"
int main(){
Mat p; for(int i:{0,2})for(int j:{0,2}){Vec a;for(int u=0;u<2;++u)for(int v=0;v<2;++v)a.push_back((i+u)*4+j+v);p.push_back(a);} emit(flat(mm(p,{{1,0},{0,1},{1,0},{0,1}})));
}

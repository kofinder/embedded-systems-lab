#include "fundamentals.hpp"
int main(){
Mat a{{1,0},{0,1}},b{{2,1},{1,2}},s;for(auto i:a){Vec row;for(auto j:b)row.push_back(cosine(i,j)*2);s.push_back(row);}double loss=0;for(int i=0;i<2;++i)loss-=std::log(softmax(s[i])[i])+std::log(softmax({s[0][i],s[1][i]})[i]);auto y=flat(s);y.push_back(loss/4);emit(y);
}

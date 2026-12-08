#include "similarity.hpp"
#include <cassert>
#include <iostream>
int main(){Emb a{},b{};a[0]=1;b[0]=-1;assert(cosine(a,b)==-1);assert(cosine(a,a)==1);auto p=probabilities({1,-1,0,1},2);assert(p[0]==p[3]);assert(std::abs(p[0]+p[1]+p[2]+p[3]-1)<1e-12);try{cosine(a,Emb{});return 1;}catch(const std::runtime_error&){}std::cout<<"Similarity tests passed\n";}

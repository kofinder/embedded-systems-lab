#include "fundamentals.hpp"
int main(){
std::string s="banana";std::map<std::string,int> counts;for(size_t i=0;i+1<s.size();++i)++counts[s.substr(i,2)];std::string best;int n=0;for(auto [p,c]:counts)if(c>n){best=p;n=c;}Vec y;for(size_t i=0;i<s.size();){int k=s.substr(i,2)==best?2:1;y.push_back(k);i+=k;}emit(y);
}

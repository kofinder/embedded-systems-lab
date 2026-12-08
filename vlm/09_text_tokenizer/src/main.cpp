#include "fundamentals.hpp"
int main(){
std::map<std::string,int> v{{"robot",3},{"sees",4},{"cat",5}};std::istringstream in("robot sees dog cat");std::string t;Vec y{1};while(in>>t)y.push_back(v.count(t)?v.at(t):0);y.push_back(2);emit(y);
}

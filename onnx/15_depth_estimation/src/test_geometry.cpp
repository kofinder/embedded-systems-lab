#include "geometry.hpp"
#include <iostream>
int main(){
 auto p=project_metric(420,290,2,500,500,320,240);
 if(std::abs(p[0]-.4)>1e-12 || std::abs(p[1]-.2)>1e-12 || p[2]!=2) return 1;
 try { project_metric(0,0,0,500,500,0,0); return 2; } catch(const std::invalid_argument&){}
 std::cout<<"Metric geometry tests passed\n";
}

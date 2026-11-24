#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Contact forces",s);
   double maxNormal=0;int samples=0;
   for(int i=0;i<1500;++i){s.step();if(s.d->ncon>0){
     for(int c=0;c<s.d->ncon;++c){double wrench[6]={};mj_contactForce(s.m,s.d,c,wrench);
       maxNormal=std::max(maxNormal,std::abs(wrench[0]));++samples;}
     if(i%200==0)std::cout<<"t="<<s.d->time<<" normal_force_peak="<<maxNormal<<"\n";
   }}std::cout<<"Contact evaluations="<<samples<<" peak_normal_N="<<maxNormal<<"\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

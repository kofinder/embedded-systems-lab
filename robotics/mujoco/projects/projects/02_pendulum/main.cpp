#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try { Simulation s(path_from_args(argc,argv)); banner("Pendulum",s);
   s.d->qpos[s.qadr("shoulder")]=0.8; s.forward();
   for(int i=0;i<1600;++i){ s.step(); if(i%160==0)
     std::cout<<"t="<<s.d->time<<" angle="<<s.pos("shoulder")<<" speed="<<s.vel("shoulder")<<"\n"; }
   return 0;
 } catch(const std::exception& e){std::cerr<<e.what()<<'\n'; return 1;}
}

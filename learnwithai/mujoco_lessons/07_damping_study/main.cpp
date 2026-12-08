#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Damping study",s);
   for(double damping: {0.05,0.5,2.0}){
     s.reset(); s.m->dof_damping[s.vadr("shoulder")]=damping;
     s.d->qpos[s.qadr("shoulder")]=0.7;s.forward();
     for(int i=0;i<1000;++i)s.step();
     std::cout<<"damping="<<damping<<" final_angle="<<s.pos("shoulder")<<" final_speed="<<s.vel("shoulder")<<"\n";
   }
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

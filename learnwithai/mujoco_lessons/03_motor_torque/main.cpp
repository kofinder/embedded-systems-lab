#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Torque motor",s);
   int motor=s.motor("shoulder_motor");
   for(int i=0;i<1600;++i){s.d->ctrl[motor]=(s.d->time<1.2 ? 0.7 : -0.7);s.step();
     if(i%200==0) std::cout<<"t="<<s.d->time<<" command="<<s.d->ctrl[motor]<<" angle="<<s.pos("shoulder")<<"\n";}
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

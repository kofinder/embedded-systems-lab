#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("External push",s);
   int id=s.body("box");
   for(int i=0;i<1600;++i){s.d->xfrc_applied[6*id+0]=(s.d->time<0.25 ? 8.0 : 0.0);
     s.step();if(i%200==0)std::cout<<"t="<<s.d->time<<" box_x="<<s.d->qpos[0]<<" vx="<<s.d->qvel[0]<<"\n";}
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

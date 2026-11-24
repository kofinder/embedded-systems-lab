#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("PD joint controller",s);
   int motor=s.motor("shoulder_motor"); const double kp=18,kd=3,target=0.55;
   for(int i=0;i<1800;++i){double error=target-s.pos("shoulder");
     s.d->ctrl[motor]=clamp(kp*error-kd*s.vel("shoulder"),-20,20);s.step();
     if(i%180==0) std::cout<<"t="<<s.d->time<<" target="<<target<<" q="<<s.pos("shoulder")<<" u="<<s.d->ctrl[motor]<<"\n";}
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

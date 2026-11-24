#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("CSV logger",s);
   auto f=csv("joint_data.csv","time,target,position,velocity,torque");
   int motor=s.motor("shoulder_motor");
   for(int i=0;i<1500;++i){const double target=0.4*std::sin(2*s.d->time);
     const double command=clamp(18*(target-s.pos("shoulder"))-3*s.vel("shoulder"),-20,20);
     s.d->ctrl[motor]=command;s.step();
     f<<s.d->time<<','<<target<<','<<s.pos("shoulder")<<','<<s.vel("shoulder")<<','<<command<<'\n';
   }
   std::cout<<"Wrote output/joint_data.csv (1500 samples)\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

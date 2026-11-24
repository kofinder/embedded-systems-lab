#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Finite-state control",s);int motor=s.motor("shoulder_motor");
   int previous=-1;
   for(int i=0;i<2200;++i){int phase=static_cast<int>(s.d->time/1.0)%4;
     const double goals[]={0.4,0.0,-0.4,0.0};double target=goals[phase];
     if(phase!=previous){std::cout<<"State changed to "<<phase<<" target="<<target<<"\n";previous=phase;}
     s.d->ctrl[motor]=clamp(18*(target-s.pos("shoulder"))-3*s.vel("shoulder"),-20,20);s.step();
   }std::cout<<"Final q="<<s.pos("shoulder")<<"\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

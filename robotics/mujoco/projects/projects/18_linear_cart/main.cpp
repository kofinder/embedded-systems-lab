#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Linear cart",s);int motor=s.motor("cart_motor");
   for(int i=0;i<1800;++i){const double target=(s.d->time<1.5?0.65:-0.35);
     s.d->ctrl[motor]=clamp(28*(target-s.pos("slide"))-9*s.vel("slide"),-30,30);
     s.step();if(i%180==0)std::cout<<"t="<<s.d->time<<" target="<<target<<" position="<<s.pos("slide")<<"\n";
   }return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

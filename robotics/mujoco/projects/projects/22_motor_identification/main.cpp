#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Motor response identification",s);
   int motor=s.motor("shoulder_motor"),dof=s.vadr("shoulder");
   s.d->ctrl[motor]=1.0;
   s.forward();
   // In zero gravity, at rest, initial angular acceleration approximates torque/inertia.
   std::cout<<"Applied control=1, initial acceleration="<<s.d->qacc[dof]<<" rad/s^2\n";
   if(std::abs(s.d->qacc[dof])>1e-8)
     std::cout<<"Approx effective inertia="<<1.0/s.d->qacc[dof]<<" kg m^2\n";
   for(int i=0;i<300;++i)s.step();
   std::cout<<"Final angle="<<s.pos("shoulder")<<" rad\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

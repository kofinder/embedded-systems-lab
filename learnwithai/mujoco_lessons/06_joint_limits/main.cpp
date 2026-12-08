#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Joint limits",s);int motor=s.motor("shoulder_motor");
   double qmax=-1e9,qmin=1e9;
   for(int i=0;i<1500;++i){s.d->ctrl[motor]=15;s.step();qmax=std::max(qmax,s.pos("shoulder"));qmin=std::min(qmin,s.pos("shoulder"));}
   std::cout<<"Configured limits [-0.6, 0.6] rad; observed range: "<<qmin<<" to "<<qmax<<"\n";
   std::cout<<"Contact/constraint solvers may allow small limit penetration.\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

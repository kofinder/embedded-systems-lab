#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Cartpole feedback",s);
   s.d->qpos[s.qadr("pole_hinge")]=0.06;s.forward();int motor=s.motor("cart_motor");
   // Educational heuristic: tune/replace these gains with an LQR controller.
   for(int i=0;i<2000;++i){double x=s.pos("cart_slide"),xdot=s.vel("cart_slide");
     double angle=s.pos("pole_hinge"),omega=s.vel("pole_hinge");
     s.d->ctrl[motor]=clamp(-4*x-6*xdot+55*angle+11*omega,-30,30);
     s.step();if(i%200==0)std::cout<<"t="<<s.d->time<<" cart="<<x<<" pole="<<angle<<" force="<<s.d->ctrl[motor]<<"\n";
   }return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

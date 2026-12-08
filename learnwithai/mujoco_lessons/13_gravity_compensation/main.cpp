#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Gravity compensation",s);
   const char* names[]={"shoulder","elbow"};const char* motors[]={"shoulder_motor","elbow_motor"};
   const double targets[]={0.25,-0.55};
   for(int k=0;k<2;++k) {
     s.d->qpos[s.qadr(names[k])]=targets[k];
   }
   s.forward();
   for(int i=0;i<1800;++i){
     // Update bias forces at current state (includes gravity and velocity terms).
     s.forward();
     for(int k=0;k<2;++k){int dof=s.vadr(names[k]);double error=targets[k]-s.pos(names[k]);
       s.d->ctrl[s.motor(motors[k])]=clamp(s.d->qfrc_bias[dof]+25*error-5*s.vel(names[k]),-30,30);
     }
     s.step();if(i%300==0)std::cout<<"t="<<s.d->time<<" shoulder="<<s.pos(names[0])<<" elbow="<<s.pos(names[1])<<"\n";
   }return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

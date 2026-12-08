#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("PID anti-windup",s);
   int motor=s.motor("shoulder_motor"); const double kp=20,kd=3,ki=2,target=-0.45;
   double integral=0;const double dt=s.m->opt.timestep;
   for(int i=0;i<2000;++i){const double e=target-s.pos("shoulder");
     integral=clamp(integral+e*dt,-2.0,2.0);
     const double u=clamp(kp*e+ki*integral-kd*s.vel("shoulder"),-20,20);
     s.d->ctrl[motor]=u;s.step();
     if(i%200==0)std::cout<<"t="<<s.d->time<<" q="<<s.pos("shoulder")<<" error="<<e<<" integral="<<integral<<"\n";}
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

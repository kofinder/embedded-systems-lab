#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Trajectory tracking",s);
   const char* names[]={"shoulder","elbow"};const char* motors[]={"shoulder_motor","elbow_motor"};
   double sumSq=0;int count=0;
   for(int i=0;i<2000;++i){s.forward();double t=s.d->time;
     for(int k=0;k<2;++k){double target=0.35*std::sin((k+1)*t);
       double target_vel=0.35*(k+1)*std::cos((k+1)*t);
       double error=target-s.pos(names[k]);sumSq+=error*error;++count;
       int dof=s.vadr(names[k]);
       s.d->ctrl[s.motor(motors[k])]=clamp(s.d->qfrc_bias[dof]+35*error+6*(target_vel-s.vel(names[k])),-30,30);
     }s.step();if(i%400==0)std::cout<<"t="<<s.d->time<<" shoulder="<<s.pos(names[0])<<" elbow="<<s.pos(names[1])<<"\n";
   }std::cout<<"Tracking RMS error (rad): "<<std::sqrt(sumSq/count)<<"\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

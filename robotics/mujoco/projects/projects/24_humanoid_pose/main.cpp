#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Humanoid pose control",s);
   const char* joints[]={"left_shoulder","left_elbow","right_shoulder","right_elbow","left_hip","left_knee","right_hip","right_knee"};
   const char* motors[]={"left_shoulder_motor","left_elbow_motor","right_shoulder_motor","right_elbow_motor","left_hip_motor","left_knee_motor","right_hip_motor","right_knee_motor"};
   const double target[]={-0.7,0.4,-0.7,0.4,0.2,-0.35,-0.2,0.35};
   for(int i=0;i<1600;++i){s.forward();
     for(int j=0;j<8;++j){int dof=s.vadr(joints[j]);double err=target[j]-s.pos(joints[j]);
       s.d->ctrl[s.motor(motors[j])]=clamp(s.d->qfrc_bias[dof]+30*err-6*s.vel(joints[j]),-40,40);
     }s.step();
     if(i%400==0)std::cout<<"t="<<s.d->time<<" left_shoulder="<<s.pos(joints[0])<<" right_shoulder="<<s.pos(joints[2])<<"\n";
   }return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

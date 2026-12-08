#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Language-to-action dataset prototype",s);
   std::string command=argc>=3?argv[2]:"wave";
   const char* joints[]={"left_shoulder","left_elbow","right_shoulder","right_elbow","left_hip","left_knee","right_hip","right_knee"};
   const char* motors[]={"left_shoulder_motor","left_elbow_motor","right_shoulder_motor","right_elbow_motor","left_hip_motor","left_knee_motor","right_hip_motor","right_knee_motor"};
   std::vector<double> target(8,0.0);
   if(command=="wave") {target[2]=-0.95;target[3]=0.75;}
   else if(command=="arms_up") {target[0]=-1.2;target[2]=-1.2;}
   else if(command=="squat") {target[4]=0.4;target[5]=-0.6;target[6]=0.4;target[7]=-0.6;}
   else if(command!="neutral") throw std::runtime_error("Unknown command. Use wave, arms_up, squat, neutral");
   auto f=csv("language_action.csv","command,time,joint,target,position,torque");
   for(int i=0;i<1200;++i){s.forward();
     for(int j=0;j<8;++j){int dof=s.vadr(joints[j]);
       double u=clamp(s.d->qfrc_bias[dof]+32*(target[j]-s.pos(joints[j]))-6*s.vel(joints[j]),-40,40);
       s.d->ctrl[s.motor(motors[j])]=u;
       if(i%20==0)f<<command<<','<<s.d->time<<','<<joints[j]<<','<<target[j]<<','<<s.pos(joints[j])<<','<<u<<'\n';
     }s.step();
   }
   std::cout<<"Instruction: "<<command<<"\nWrote output/language_action.csv\n";
   std::cout<<"This is a rule-based instruction-to-action generator, NOT a trained VLA model.\n";
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

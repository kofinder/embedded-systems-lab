#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Parallel gripper",s);
   int left=s.motor("left_motor"),right=s.motor("right_motor");
   for(int i=0;i<1800;++i){double target=(s.d->time<1.7?0.11:0.01);
     double ql=s.pos("left_slide"),qr=s.pos("right_slide");
     s.d->ctrl[left]=clamp(35*(target-ql)-5*s.vel("left_slide"),-6,6);
     s.d->ctrl[right]=clamp(35*(target-qr)-5*s.vel("right_slide"),-6,6);
     s.step();if(i%180==0)std::cout<<"t="<<s.d->time<<" left="<<ql<<" right="<<qr<<" gap_est="<<0.34-ql-qr<<"\n";
   }return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Forward kinematics",s);
   const double q1=0.4,q2=-0.65;s.d->qpos[s.qadr("shoulder")]=q1;s.d->qpos[s.qadr("elbow")]=q2;s.forward();
   int tip=s.site("tip");const double* xyz=&s.d->site_xpos[3*tip];
   const double expected_x=0.5*std::cos(q1)+0.4*std::cos(q1+q2);
   const double expected_y=0.5*std::sin(q1)+0.4*std::sin(q1+q2);
   std::cout<<"MuJoCo tip: ("<<xyz[0]<<','<<xyz[1]<<','<<xyz[2]<<")\n";
   std::cout<<"Analytic xy: ("<<expected_x<<','<<expected_y<<")\n";
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

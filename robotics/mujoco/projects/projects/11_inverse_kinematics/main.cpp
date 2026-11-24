#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Inverse kinematics",s);
   constexpr double L1=0.5,L2=0.4,x=0.65,y=0.20;
   const double c=(x*x+y*y-L1*L1-L2*L2)/(2*L1*L2);
   if(std::abs(c)>1.0)throw std::runtime_error("Target unreachable");
   const double q2=std::acos(c);
   const double q1=std::atan2(y,x)-std::atan2(L2*std::sin(q2),L1+L2*std::cos(q2));
   s.d->qpos[s.qadr("shoulder")]=q1;s.d->qpos[s.qadr("elbow")]=q2;s.forward();
   int tip=s.site("tip");const double* p=&s.d->site_xpos[3*tip];
   std::cout<<"target=("<<x<<','<<y<<") joint angles=("<<q1<<','<<q2<<")\n";
   std::cout<<"actual=("<<p[0]<<','<<p[1]<<") planar error="<<std::hypot(p[0]-x,p[1]-y)<<"\n";
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

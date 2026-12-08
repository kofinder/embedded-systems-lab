#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Jacobian",s);
   s.d->qpos[s.qadr("shoulder")]=0.25;s.d->qpos[s.qadr("elbow")]=0.5;s.forward();
   std::vector<double> J(3*s.m->nv,0.0);
   mj_jacSite(s.m,s.d,J.data(),nullptr,s.site("tip"));
   const int i=s.vadr("shoulder"),j=s.vadr("elbow");
   const double v1=0.3,v2=-0.2;
   double vx=J[i]*v1+J[j]*v2;
   double vy=J[s.m->nv+i]*v1+J[s.m->nv+j]*v2;
   std::cout<<"Planar tip velocity: vx="<<vx<<" vy="<<vy<<"\n";
   std::cout<<"J11="<<J[i]<<" J12="<<J[j]<<" J21="<<J[s.m->nv+i]<<" J22="<<J[s.m->nv+j]<<"\n";
   return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

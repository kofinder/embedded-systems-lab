#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Humanoid model inventory",s);
   for(int j=0;j<s.m->njnt;++j){const char* name=mj_id2name(s.m,mjOBJ_JOINT,j);
     std::cout<<"joint["<<j<<"]="<<(name?name:"(unnamed)")
              <<" qadr="<<s.m->jnt_qposadr[j]<<" vadr="<<s.m->jnt_dofadr[j]
              <<" range=["<<s.m->jnt_range[2*j]<<','<<s.m->jnt_range[2*j+1]<<"]\n";
   }
   for(int a=0;a<s.m->nu;++a){const char* name=mj_id2name(s.m,mjOBJ_ACTUATOR,a);
     std::cout<<"actuator["<<a<<"]="<<(name?name:"(unnamed)")<<"\n";
   }return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

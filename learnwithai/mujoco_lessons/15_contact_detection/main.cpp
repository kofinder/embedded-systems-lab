#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Contact detection",s);
   int first=-1,maxContacts=0;
   for(int i=0;i<1000;++i){s.step();maxContacts=std::max(maxContacts,s.d->ncon);
     if(first<0 && s.d->ncon>0){first=i;std::cout<<"First contact at t="<<s.d->time<<"s\n";}
     if(i%100==0)std::cout<<"t="<<s.d->time<<" contacts="<<s.d->ncon<<" z="<<s.d->qpos[2]<<"\n";
   }std::cout<<"Max contact count="<<maxContacts<<"\n";return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

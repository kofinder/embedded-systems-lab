#include "lesson.hpp"
using namespace lesson;

int main(int argc, char** argv) {
  try {
    Simulation s(path_from_args(argc, argv)); banner("Free fall", s);
    for(int i=0;i<850;++i) {
      s.step();
      if(i%100==0) std::cout << "t="<<s.d->time<<" z="<<s.d->qpos[2]<<" vz="<<s.d->qvel[2]<<"\n";
    }
    return 0;
  } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }
}

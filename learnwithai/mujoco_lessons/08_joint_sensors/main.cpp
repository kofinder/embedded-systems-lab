#include "lesson.hpp"
using namespace lesson;

int main(int argc,char** argv){
 try {Simulation s(path_from_args(argc,argv));banner("Joint sensors",s);
   int angle=s.sensor("angle_sensor"),speed=s.sensor("speed_sensor");
   s.d->qpos[s.qadr("shoulder")]=0.6;s.forward();
   for(int i=0;i<1200;++i){s.step();if(i%200==0){
     std::cout<<"angle="<<s.d->sensordata[s.m->sensor_adr[angle]]
              <<" angular_speed="<<s.d->sensordata[s.m->sensor_adr[speed]]<<"\n";
   }}return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}

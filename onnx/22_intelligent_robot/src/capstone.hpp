#pragma once
#include "policy.hpp"
#include <string>
#include <vector>
#include <iostream>
struct Task{const char* name;int red,blue,choice,missing;const char* expected;};
inline const std::array<Task,6> tasks{{{"red",3,17,0,-1,"SUCCESS"},{"blue",3,17,1,-1,"SUCCESS"},{"swapped",17,3,0,-1,"SUCCESS"},{"missing",3,17,0,10,"FAULT"},{"unknown",3,17,2,-1,"FAULT"},{"timeout",3,17,1,-1,"TIMEOUT"}}};
using Frame=std::array<unsigned char,63>;
inline Frame frame(int red,int blue,bool missing){if(red<0||red>20||blue<0||blue>20||red==blue)throw std::runtime_error("marker layout");Frame f{};if(!missing)f[3*red]=255;f[3*blue+2]=255;return f;}
inline Observation perceive(const Frame& f,int choice,double q,double v){int r=-1,b=-1;for(int i=0;i<21;++i){if(f[3*i]==255&&f[3*i+1]==0&&f[3*i+2]==0){if(r!=-1)throw std::runtime_error("duplicate red");r=i;}if(f[3*i]==0&&f[3*i+1]==0&&f[3*i+2]==255){if(b!=-1)throw std::runtime_error("duplicate blue");b=i;}}if(std::abs(q)>1.5)throw std::runtime_error("state bound");return observe(r,b,choice,q,v);}
inline float target(const Observation& x){float t=0;for(int c=0;c<2;++c)for(int i=0;i<21;++i)t+=x.image[c*21+i]*x.language[c]*(float(i)/10-1);return t;}
inline float expert(const Observation& x){return std::clamp(2*(target(x)-x.state[0])-.5f*x.state[1],-1.f,1.f);}
struct ReferencePlant{double q=0,v=0,time=0,ctrl=0;void step(double a){ctrl=a;for(int i=0;i<5;++i){v+=(a-.15*v)/.12*.002;q+=v*.002;time+=.002;}}void stop(){ctrl=0;}};
using Row=std::array<double,5>;
struct Result{std::string status="TIMEOUT";std::vector<Row> rows;};
template<class Plant,class Predict> Result episode(const Task& t,Plant& p,Predict predict){Result result;int settled=0;try{for(int i=0;i<(std::string(t.name)=="timeout"?1:300);++i){auto x=perceive(frame(t.red,t.blue,i==t.missing),t.choice,p.q,p.v);auto g=target(x);auto a=decode(predict(x));result.rows.push_back({p.time,p.q,p.v,g,a});p.step(a);if(!std::isfinite(p.q)||!std::isfinite(p.v)||std::abs(p.q)>1.5||std::abs(p.v)>20)throw std::runtime_error("post-step state");settled=(std::abs(p.q-g)<=.03&&std::abs(p.v)<=.05)?settled+1:0;if(settled>=10){result.status="SUCCESS";break;}}}catch(const std::exception& e){result.status="FAULT";std::cerr<<t.name<<": "<<e.what()<<'\n';}p.stop();return result;}

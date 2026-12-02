#include "vla.hpp"
#include <iostream>
#include <iomanip>
int main(int argc,char** argv) {
    try {
        if(argc!=2 && argc!=3 && argc!=5) { std::cerr<<"Usage: tiny_vla_demo WEIGHTS ['pick red' [x y]]\n"; return 2; }
        const auto w=vla::load(argv[1]);
        if (argc==2) {
            for (const std::string command : {"pick red", "pick blue"}) {
                vla::XY pos{}; bool reached=false;
                for (int t=0;t<20;++t) {
                    auto x=vla::observe(vla::scene(),command,pos); auto z=vla::fuse(x);
                    if(std::max(std::abs(z[0]-pos[0]),std::abs(z[1]-pos[1]))<0.01f) { std::cout<<command<<": reached target at step "<<t<<'\n'; reached=true; break; }
                    pos=vla::advance(pos,vla::predict(x,w));
                    std::cout<<command<<": step="<<t+1<<" state="<<pos[0]<<','<<pos[1]<<'\n';
                }
                if(!reached) throw std::runtime_error("Simulation stopped: step limit");
            }
            return 0;
        }
        const std::string command=argv[2];
        vla::XY state{};
        if(argc==5) {
            state={std::stof(argv[3]),std::stof(argv[4])};
            auto a=vla::predict(vla::observe(vla::scene(),command,state),w);
            std::cout<<std::setprecision(9)<<a[0]<<' '<<a[1]<<'\n'; return 0;
        }
        for(int t=0;t<20;++t) {
            auto x=vla::observe(vla::scene(),command,state); auto z=vla::fuse(x);
            if(std::max(std::abs(z[0]-state[0]),std::abs(z[1]-state[1]))<0.01f) {
                std::cout<<"Reached target at step "<<t<<'\n'; return 0;
            }
            state=vla::advance(state,vla::predict(x,w));
            std::cout<<"step="<<t+1<<" state="<<state[0]<<','<<state[1]<<'\n';
        }
        std::cerr<<"Simulation stopped: step limit\n"; return 1;
    } catch(const std::exception& e) { std::cerr<<e.what()<<'\n'; return 1; }
}

#include "lab.hpp"
int main(int argc,char** argv) try {
    lab::Model model(argc>1?argv[1]:"models/policy.onnx");int state=0,steps=0;
    while(state!=6 && steps<20){
        std::vector<float> obs(7,0);obs.at(state)=1;auto q=model.run(obs,{1,7});
        lab::require(q.data.size()==2,"Expected two action values");
        int action=static_cast<int>(std::max_element(q.data.begin(),q.data.end())-q.data.begin());
        int next=std::clamp(state+(action==0?-1:1),0,6);
        std::cout<<state<<" -> "<<next<<" q="<<q.data[0]<<","<<q.data[1]<<'\n';state=next;++steps;
    }
    lab::require(state==6 && steps==6,"Policy did not reach goal in six steps");
    std::cout<<"PASS: learned policy reached goal\n";return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

#include "lab.hpp"
int main(int argc,char** argv){
    try {
        if(argc!=2)throw std::runtime_error("usage: demo fixture.txt");
        std::ifstream in(argv[1]); if(!in) throw std::runtime_error("cannot open fixture"); std::string word; Vec y; while(in>>word)y.push_back(word=="red"?1:word=="square"?2:word=="blue"?3:0); emit(y);
        return 0;
    } catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}

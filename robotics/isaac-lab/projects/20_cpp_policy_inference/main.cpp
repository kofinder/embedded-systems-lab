#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
int main(int argc,char** argv) {
    if (argc!=2) { std::cerr<<"Usage: policy_infer weights.txt\n";return 1; }
    std::ifstream in(argv[1]);
    double w,b,limit; if (!(in>>w>>b>>limit) || !std::isfinite(w) || !std::isfinite(b) || !(limit>0)) {
        std::cerr<<"Invalid model file\n";return 1;
    }
    const double relative_target=0.65;
    const double action=std::clamp(w*relative_target+b,-limit,limit);
    if(!std::isfinite(action)) return 1;
    std::cout<<"observation="<<relative_target<<" action="<<action<<" rad\n";
    return 0;
}

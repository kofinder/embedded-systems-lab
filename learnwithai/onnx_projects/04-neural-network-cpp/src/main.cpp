#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
using Vec=std::array<double,2>;
struct Net {
    std::array<Vec,4> w{}; std::array<double,4> b{},v{}; double c=0;
    Net(){std::mt19937 gen(42);std::uniform_real_distribution<double> dis(-1,1);
        for(size_t j=0;j<4;++j){for(auto& a:w[j])a=dis(gen);v[j]=dis(gen);}}
    double forward(const Vec& x,std::array<double,4>& h) const {
        double z=c;for(size_t j=0;j<4;++j){h[j]=std::tanh(b[j]+w[j][0]*x[0]+w[j][1]*x[1]);z+=v[j]*h[j];}
        return 1/(1+std::exp(-z));
    }
    void learn(const Vec& x,double target,double lr){
        std::array<double,4> h{};double p=forward(x,h);double dz=p-target; // sigmoid + BCE
        for(size_t j=0;j<4;++j){double dh=dz*v[j]*(1-h[j]*h[j]);
            v[j]-=lr*dz*h[j];b[j]-=lr*dh;
            for(size_t i=0;i<2;++i)w[j][i]-=lr*dh*x[i];}
        c-=lr*dz;
    }
};
int main() try {
    Net net;const std::array<Vec,4> x{{{0,0},{0,1},{1,0},{1,1}}};const std::array<int,4> y{0,1,1,0};
    for(int epoch=0;epoch<6000;++epoch)for(size_t i=0;i<x.size();++i)net.learn(x[i],y[i],0.1);
    for(size_t i=0;i<x.size();++i){std::array<double,4> h{};double p=net.forward(x[i],h);
        std::cout<<x[i][0]<<' '<<x[i][1]<<" -> "<<p<<'\n';
        if((p>=0.5)!=static_cast<bool>(y[i]))throw std::runtime_error("XOR training failed");}
    std::ofstream out("weights.txt");out<<std::setprecision(17);
    for(const auto& row:net.w)for(auto a:row)out<<a<<' ';
    for(auto a:net.b)out<<a<<' ';
    for(auto a:net.v)out<<a<<' ';
    out<<net.c<<'\n';out.close();if(!out)throw std::runtime_error("Weight write failed");
    std::cout<<"PASS: trained XOR; wrote weights.txt\n";return 0;
} catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}

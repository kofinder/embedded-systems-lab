#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
struct JointSafety { double position_min, position_max, torque_max; };
struct JointCommand { double desired_position, desired_torque; };
JointCommand validate(JointCommand cmd, JointSafety limit) {
    if (!std::isfinite(cmd.desired_position) || !std::isfinite(cmd.desired_torque))
        throw std::invalid_argument("Non-finite action");
    cmd.desired_position=std::clamp(cmd.desired_position,limit.position_min,limit.position_max);
    cmd.desired_torque=std::clamp(cmd.desired_torque,-limit.torque_max,limit.torque_max);
    return cmd;
}
int main(int argc,char** argv) {
    JointSafety limits{-1.57,1.57,3.0};
    try {
        auto safe=validate({2.1,6.0},limits);
        std::cout<<std::fixed<<std::setprecision(3)<<"safe_position="<<safe.desired_position
                 <<" safe_torque="<<safe.desired_torque<<"\n";
        if (argc>1) {
            std::ofstream f(argv[1]);
            if(!f) throw std::runtime_error("Cannot write output");
            f<<"position_rad,torque_nm\n"<<safe.desired_position<<","<<safe.desired_torque<<"\n";
        }
        return 0;
    } catch(const std::exception& e) {std::cerr<<e.what()<<"\n";return 1;}
}

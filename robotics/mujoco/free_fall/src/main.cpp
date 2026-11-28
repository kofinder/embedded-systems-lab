#include <simulator/helpers.hpp>
#include <exception>
#include <iomanip>
#include <iostream>

int main(int argc, char** argv) {
    try {
        simulator::Simulator sim{simulator::path_from_args(argc, argv)};
        const int ball = sim.body("ball");
        std::cout << "time_s,height_m\n" << std::fixed << std::setprecision(12);
        for (int i = 0; i <= 500; ++i) {
            sim.forward();
            std::cout << sim.d->time << ',' << sim.d->xpos[3 * ball + 2] << '\n';
            if (i < 500) {
                sim.step();
            }
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}

#include "lab.hpp"
int main(int argc, char** argv) {
    try {
        if(argc != 2) throw std::runtime_error("Usage: demo FIXTURE");
        auto x = vla::load_observation(argv[1]);
        vla::print_values(x);
        return 0;
    } catch(const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}

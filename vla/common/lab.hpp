#pragma once
#include "vla.hpp"
#include <iostream>
#include <iomanip>

namespace vla {
    
    inline Observation load_observation(const std::string& path) {
        std::ifstream file(path);
        int rx,ry,bx,by; std::string color, extra; XY state{};
        if (!(file >> rx >> ry >> bx >> by >> color >> state[0] >> state[1]) || (file >> extra))
            throw std::runtime_error("invalid fixture: " + path);
        return observe(scene(rx,ry,bx,by), "pick " + color, state);
    }

    template <typename T> void print_values(const T& values) {
        std::cout << std::setprecision(9);
        bool first = true;
        for (auto v : values) { if(!first) std::cout << ' '; std::cout << v; first=false; }
        std::cout << '\n';
    }
}

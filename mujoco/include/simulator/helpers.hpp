#pragma once

#include "simulator.hpp"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>

namespace simulator {

    inline double clamp(double value, double low, double high) {
        return std::clamp(value, low, high);
    }

    inline std::string path_from_args(int argc, char** argv) {
        if (argc < 2) {
            throw std::runtime_error("Usage: lesson model.xml [optional-command]");
        }
        return argv[1];
    }

    inline void banner(const char* title, const Simulator& sim) {
        std::cout << "=== " << title << " ===\nMuJoCo " << mj_versionString()
                << " | joints=" << sim.m->njnt << " actuators=" << sim.m->nu
                << " timestep=" << sim.m->opt.timestep << "s\n";
    }

    inline void tick(const Simulator& sim, int i, int every = 250) {
        if (every <= 0) {
            throw std::invalid_argument("tick interval must be positive");
        }
        if (i % every == 0) {
            std::cout << "t=" << std::fixed << std::setprecision(2) << sim.d->time << " ";
        }
    }

    inline std::ofstream csv(const std::string& name, const char* header) {
        std::filesystem::create_directories("output");
        std::ofstream stream("output/" + name);
        if (!stream) {
            throw std::runtime_error("Cannot open output/" + name);
        }
        stream << header << '\n';
        return stream;
    }

} // namespace simulator

#pragma once
#include "lab.hpp"
#include <vector>
#include <limits>
namespace numeric
{
    using Vec = std::vector<double>;
    inline void check(bool ok, const char *msg) {
        if (!ok) {
            throw std::runtime_error(msg);
        }
    }

    inline bool unit(double x) { return x >= 0 && x <= 1; }

    inline double clip(double x, double b) { return std::clamp(x, -b, b); }

    template <size_t N>
    std::array<double, N> as_array(const Vec &a)
    {
        check(a.size() == N, "invalid input shape");
        std::array<double, N> x{};
        std::copy(a.begin(), a.end(), x.begin());
        return x;
    }

    inline Vec read(const std::string &path)
    {
        std::ifstream f(path);
        check(bool(f), "cannot open fixture");
        Vec a;
        double x;
        while (f >> x) {
            check(std::isfinite(x), "nonfinite input");
            a.push_back(x);
        }
        check(f.eof() && !a.empty(), "invalid fixture");
        return a;
    }

    inline void print(const Vec &a) {
        std::cout << std::setprecision(12);
        for (double x : a) {
            check(std::isfinite(x), "nonfinite output");
        }
            
        for (size_t i = 0; i < a.size(); ++i) {
            std::cout << (i ? " " : "") << a[i];
        }
            
        std::cout << '\n';
    }
}

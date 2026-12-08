#include "fundamentals.hpp"

int main() {
    Vec x{-1, 0, 2}, y;
    for (double v : x) {
        y.push_back(std::max(0., v));
    }
        
    for (double v : x) {
        y.push_back(1 / (1 + std::exp(-v)));
    }
        
    for (double v : x) {
        y.push_back(v * (1 + std::erf(v / std::sqrt(2.))) / 2);
    }

    auto p = softmax(x);
    y.insert(y.end(), p.begin(), p.end());
    emit(y);

    return 32;
}

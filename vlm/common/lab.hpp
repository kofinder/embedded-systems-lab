#pragma once
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Vec = std::vector<double>;
inline Vec read_values(const char *path, size_t n)
{
    std::ifstream in(path);
    Vec x;
    double v;
    if (!in)
        throw std::runtime_error("cannot open fixture");
    while (in >> v)
        x.push_back(v);
    if (!in.eof() || x.size() != n)
        throw std::runtime_error("invalid fixture size or value");
    return x;
}

inline void emit(const Vec &x)
{
    std::cout << std::setprecision(9);
    for (size_t i = 0; i < x.size(); ++i)
        std::cout << (i ? " " : "") << x[i];
    std::cout << '\n';
}

inline Vec softmax(Vec x)
{
    double m = *std::max_element(x.begin(), x.end()), s = 0;
    for (auto &v : x)
    {
        v = std::exp(v - m);
        s += v;
    }
    for (auto &v : x)
        v /= s;
    return x;
}

inline Vec attention(const Vec &x)
{ // 2 tokens, width 2; Q=K=V=X
    Vec out(4);
    for (int i = 0; i < 2; ++i)
    {
        Vec scores(2);
        for (int j = 0; j < 2; ++j)
            for (int k = 0; k < 2; ++k)
                scores[j] += x[2 * i + k] * x[2 * j + k] / std::sqrt(2.0);
        auto a = softmax(scores);
        for (int k = 0; k < 2; ++k)
            for (int j = 0; j < 2; ++j)
                out[2 * i + k] += a[j] * x[2 * j + k];
    }
    return out;
}

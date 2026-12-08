#pragma once
#include <array>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <string>
namespace vla
{
    constexpr int size = 8;
    using XY = std::array<float, 2>;
    using Observation = std::array<float, 8>;
    using Image = std::array<float, size * size * 3>;
    using Weights = std::array<std::array<float, 5>, 2>;
    inline Image scene(int rx = 6, int ry = 5, int bx = 1, int by = 2)
    {
        for (int v : {rx, ry, bx, by})
            if (v < 0 || v >= size)
                throw std::runtime_error("object outside grid");
        Image im{};
        im[(ry * size + rx) * 3] = 1;
        im[(by * size + bx) * 3 + 2] = 1;
        return im;
    }
    inline Observation observe(const Image &im, const std::string &command, XY state)
    {
        Observation x{};
        for (float pixel : im)
            if (!std::isfinite(pixel))
                throw std::runtime_error("invalid image");
        for (int i = 0; i < 2; ++i)
        {
            int count = 0;
            for (int y = 0; y < size; ++y)
                for (int a = 0; a < size; ++a)
                {
                    if (im[(y * size + a) * 3 + 2 * i] == 1)
                    {
                        x[2 * i] = float(a) / (size - 1);
                        x[2 * i + 1] = float(y) / (size - 1);
                        ++count;
                    }
                }
            if (count != 1)
                throw std::runtime_error("invalid target pixels");
            if (!std::isfinite(state[i]) || state[i] < 0 || state[i] > 1)
                throw std::runtime_error("invalid state");
            x[6 + i] = state[i];
        }
        if (command == "pick red")
            x[4] = 1;
        else if (command == "pick blue")
            x[5] = 1;
        else
            throw std::runtime_error("unsupported command");
        return x;
    }
    inline std::array<float, 4> fuse(const Observation &x)
    {
        return {x[0] * x[4] + x[2] * x[5], x[1] * x[4] + x[3] * x[5], x[6], x[7]};
    }
    inline Weights load(const std::string &path)
    {
        std::ifstream file(path);
        if (!file)
            throw std::runtime_error("cannot open weights: " + path);
        Weights w{};
        std::string line, token;
        for (auto &row : w)
        {
            if (!std::getline(file, line))
                throw std::runtime_error("missing row");
            std::istringstream ss(line);
            for (auto &val : row)
            {
                if (!std::getline(ss, token, ','))
                    throw std::runtime_error("missing weight");
                std::size_t used = 0;
                val = std::stof(token, &used);
                if (used != token.size() || !std::isfinite(val))
                    throw std::runtime_error("invalid weight");
            }
            if (std::getline(ss, token, ','))
                throw std::runtime_error("extra weight");
        }
        if (std::getline(file, line))
            throw std::runtime_error("extra row");
        return w;
    }
    inline XY predict(const Observation &x, const Weights &w)
    {
        auto z = fuse(x);
        XY a{};
        for (int i = 0; i < 2; ++i)
        {
            a[i] = w[i][4];
            for (int j = 0; j < 4; ++j)
                a[i] += w[i][j] * z[j];
        }
        return a;
    }
    inline XY advance(XY s, XY a)
    {
        for (int i = 0; i < 2; ++i)
        {
            if (!std::isfinite(a[i]))
                throw std::runtime_error("invalid action; stop");
            s[i] = std::clamp(s[i] + std::clamp(a[i], -1.f / (size - 1), 1.f / (size - 1)), 0.f, 1.f);
        }
        return s;
    }
}

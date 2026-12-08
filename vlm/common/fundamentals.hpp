#pragma once
#include "lab.hpp"
#include <map>
#include <sstream>

using Mat = std::vector<Vec>;

inline double dot(const Vec &a, const Vec &b) {
    double s = 0;
    for (size_t i = 0; i < a.size(); ++i) {
        s += a[i] * b[i];
    }
    return s;
}

inline double cosine(const Vec &a, const Vec &b) { 
    return dot(a, b) / std::sqrt(dot(a, a) * dot(b, b)); 
}

inline Vec flat(const Mat &a) {
    Vec y;
    for (auto row : a) {
        y.insert(y.end(), row.begin(), row.end());
    }
        
    return y;
}

inline Mat mm(const Mat &a, const Mat &b) {
    Mat y(a.size(), Vec(b[0].size()));
    for (size_t i = 0; i < a.size(); ++i) {
        for (size_t j = 0; j < b[0].size(); ++j) {
            for (size_t k = 0; k < b.size(); ++k) {
                y[i][j] += a[i][k] * b[k][j];
            }
        }
    }
        
    return y;
}

inline Mat att(const Mat &q, const Mat &k, const Mat &v, bool causal = false) {
    Mat y;
    for (size_t i = 0; i < q.size(); ++i) {
        size_t n = causal ? i + 1 : k.size();
        Vec s;
        for (size_t j = 0; j < n; ++j) {
            s.push_back(dot(q[i], k[j]) / std::sqrt(q[i].size()));
        }
        auto w = softmax(s);
        Vec z(v[0].size());
        for (size_t j = 0; j < n; ++j) {
            for (size_t c = 0; c < z.size(); ++c) {
                z[c] += w[j] * v[j][c];
            }
        }
        y.push_back(z);
    }
    return y;
}


inline Vec norm(Vec x) {
    double m = 0, s = 0;
    for (double v : x) {
        m += v;
    }
    m /= x.size();
    for (double v : x) {
        s += (v - m) * (v - m);
    }
    s = std::sqrt(s / x.size() + 1e-5);
    for (auto &v : x) {
        v = (v - m) / s;
    }
    return x;
}

inline Mat block(const Mat &x, bool causal = false) {
    auto h = att(x, x, x, causal);
    for (size_t i = 0; i < x.size(); ++i) {
        for (size_t j = 0; j < x[i].size(); ++j) {
            h[i][j] += x[i][j];
        }
        h[i] = norm(h[i]);
        for (auto &v : h[i]) {
            v += std::max(0., .5 * v);
        }
        h[i] = norm(h[i]);
    }
    
    return h;
}

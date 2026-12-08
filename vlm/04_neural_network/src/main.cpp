#include "fundamentals.hpp"
int main()
{
    double w = 0, b = 0;
    for (int i = 0; i < 20; ++i)
    {
        double e = 2 * w + b - 5;
        w -= .1 * e * 2;
        b -= .1 * e;
    }
    emit({w, b, 2 * w + b});
}

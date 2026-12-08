#include "fundamentals.hpp"

int main() {
    Vec x{1,2,3,4,5,6};
    Vec y{x[4]};

    for(int j=0; j<3; ++j) {
        for(int i=0; i<2; ++i) {
            int offset = i * 3 + j;
            y.push_back(x[offset]);
        }
    }

    emit(y);

    return 32;
}


#include "fundamentals.hpp"

int main() {
    Mat a{{1,2},{3,4}};
    Mat b{{2,0},{1,2}}; 
    auto y = flat(mm(a,b)); 
    y.push_back(cosine(a[0],a[1])); 
    emit(y);

    return 32;
}

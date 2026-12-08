
#include <iostream>
#include <vector>

int main()
{
    std::vector<double> x{
        1, 2, 3, 4, 5, 6
    };

    std::cout << "Elements: "
              << x.size() << '\n';

    std::cout << "Element size: "
              << sizeof(double) << " bytes\n";

    std::cout << "Buffer size: "
              << x.size() * sizeof(double)
              << " bytes\n";

    for (std::size_t i = 0; i < x.size(); ++i)
    {
        std::cout
            << "x[" << i << "] = "
            << x[i]
            << ", address = "
            << static_cast<const void*>(&x[i])
            << '\n';
    }

    return 0;
}

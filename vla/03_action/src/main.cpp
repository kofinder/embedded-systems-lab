#include "lab.hpp"
int main(int argc, char **argv)
{
    try
    {
        if (argc != 2)
            throw std::runtime_error("Usage: demo FIXTURE");
        auto x = vla::load_observation(argv[1]);
        auto z = vla::fuse(x);
        float dx = z[0] - z[2], dy = z[1] - z[3], limit = 1.f / 7;
        vla::print_values(std::array<float, 4>{dx, dy, std::clamp(dx, -limit, limit), std::clamp(dy, -limit, limit)});
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << e.what() << '\n';
        return 1;
    }
}

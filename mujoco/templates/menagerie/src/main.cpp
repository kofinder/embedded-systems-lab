#include <menagerie/RobotStarter.hpp>
#include <exception>
#include <iostream>

int main(int argc, char** argv) {
    try {
        return robotics::menagerie::run(argc, argv);
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}

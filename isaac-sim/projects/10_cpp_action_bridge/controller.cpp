#include <cmath>
#include <fstream>
#include <iostream>
#include <string>
int main(int argc, char** argv) {
    if (argc != 2) { std::cerr << "Usage: controller <command.txt>\n"; return 2; }
    std::ifstream in(argv[1]);
    std::string joint; double target = 0.0;
    if (!(in >> joint >> target) || joint != "shoulder" || !std::isfinite(target)) {
        std::cerr << "Rejected: malformed or unknown command\n"; return 3;
    }
    if (target < -1.2 || target > 1.2) { std::cerr << "Rejected: joint limit\n"; return 4; }
    std::cout << "Accepted command: " << joint << " = " << target << " rad\n";
    return 0;
}

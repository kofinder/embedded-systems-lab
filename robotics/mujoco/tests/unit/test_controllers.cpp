#include <controllers/PDController.hpp>
#include <controllers/PIDController.hpp>
#include <cmath>
#include <iostream>
#include <stdexcept>

using robotics::controllers::PDController;
using robotics::controllers::PIDController;

void near(double actual, double expected) {
    if (std::abs(actual - expected) > 1e-10 || !std::isfinite(actual)) {
        throw std::runtime_error("Unexpected controller output");
    }
}

int main() {
    PDController pd(20, 2, -20, 20);
    near(pd.update(.8, .4, 1), 6);
    near(pd.update(.8, .4, 1, 1), 8);
    near(pd.update(10, 0, 0), 20);
    near(pd.update(-10, 0, 0), -20);
    PIDController pid(2, 4, 1, -20, 20);
    near(pid.update(1, 0, 0, .1), 2.4);
    near(pid.update(1, 0, 0, .1), 2.8);
    near(pid.update(1, 1, 0, .1), .8);
    pid.reset();
    near(pid.update(1, 1, 0, .1), 0);
    bool rejected = false;
    try { pid.update(1, 0, 0, 0); } catch (const std::invalid_argument&) { rejected = true; }
    if (!rejected) throw std::runtime_error("Invalid dt accepted");
    PIDController bounded(20, 10, 2, -20, 20);
    for (int i=0; i<100; ++i) near(bounded.update(10, 0, 0, .01), 20);
    near(bounded.update(0, 0, 0, .01), 0);
    std::cout << "PD, PID, limits and anti-windup passed\n";
}

#pragma once

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace robotics::controllers {

// Position PID with velocity feedback and conditional integration anti-windup.
// One instance per controlled coordinate. Reset between independent trials.
class PIDController {
public:
    PIDController(double kp, double ki, double kd, double min_output, double max_output)
        : kp_(kp), ki_(ki), kd_(kd), min_output_(min_output), max_output_(max_output) {
        if (!std::isfinite(kp) || !std::isfinite(ki) || !std::isfinite(kd) ||
            kp < 0 || ki < 0 || kd < 0 || !std::isfinite(min_output) ||
            !std::isfinite(max_output) || min_output > max_output) {
            throw std::invalid_argument("Invalid PID gains or output limits");
        }
    }

    double update(double target_pos, double current_pos, double current_vel,
                  double dt, double target_vel = 0.0) {
        if (!std::isfinite(dt) || dt <= 0) {
            throw std::invalid_argument("PID timestep must be finite and positive");
        }
        const double error = target_pos - current_pos;
        const double p = kp_ * error;
        const double d = kd_ * (target_vel - current_vel);
        const double candidate_integral = integral_ + error * dt;
        const double candidate_output = p + ki_ * candidate_integral + d;
        // Integrate if unsaturated or if the error drives output out of saturation.
        if ((candidate_output >= min_output_ && candidate_output <= max_output_) ||
            (candidate_output > max_output_ && error < 0.0) ||
            (candidate_output < min_output_ && error > 0.0)) {
            integral_ = candidate_integral;
        }
        return std::clamp(p + ki_ * integral_ + d, min_output_, max_output_);
    }

    void reset() noexcept { integral_ = 0.0; }

private:
    double kp_, ki_, kd_;
    double min_output_, max_output_;
    double integral_ = 0.0;
};

} // namespace robotics::controllers

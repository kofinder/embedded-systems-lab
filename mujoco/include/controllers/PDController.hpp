#pragma once

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace robotics::controllers {

// Engine-independent joint PD control. Gains and limits use consistent SI units.
class PDController {
public:
    PDController(double kp, double kd, double min_output, double max_output)
        : kp_(kp), kd_(kd), min_output_(min_output), max_output_(max_output) {
        if (!std::isfinite(kp) || !std::isfinite(kd) || kp < 0 || kd < 0 ||
            !std::isfinite(min_output) || !std::isfinite(max_output) || min_output > max_output) {
            throw std::invalid_argument("Invalid PD gains or output limits");
        }
    }

    double update(double target_pos, double current_pos, double current_vel,
                  double target_vel = 0.0) const {
        const double position_error = target_pos - current_pos;
        const double velocity_error = target_vel - current_vel;
        return std::clamp(kp_ * position_error + kd_ * velocity_error,
                          min_output_, max_output_);
    }

private:
    double kp_, kd_;
    double min_output_, max_output_;
};

} // namespace robotics::controllers

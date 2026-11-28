#pragma once

#include <algorithm> // For std::clamp

class PDController {

    private:

        double kp_; // Proportional gain
        double kd_; // Derivative gain
        double prev_error_; // Previous error for derivative calculation

        double min_output_ = -20.0; // Minimum output limit
        double max_output_ = 20.0;  // Maximum output limit

    public:

        PDController(
            double kp, double kd, 
            double min_output, double max_output
        ) : kp_(kp), kd_(kd), prev_error_(0.0), min_output_(min_output), max_output_(max_output ) {} 

        double update(double target_pos, double current_pos, double current_vel, double target_vel = 0.0) {

            const double position_error = target_pos - current_pos;
            const double velocity_error = target_vel - current_vel;

            const double output = kp_ * position_error + kd_ * velocity_error;

           const double clamped_output = std::clamp(output, min_output_, max_output_);

            prev_error_ = position_error;

            return clamped_output;
        }
};
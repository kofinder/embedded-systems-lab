#pragma once

#include <algorithm> // For std::clamp

class PIDController {

    private:

        double kp_; // Proportional gain
        double ki_; // Integral gain
        double kd_; // Derivative gain
        double prev_error_; // Previous error for derivative calculation
        double integral_ = 0.0; // Integral of the error

        double min_output_ = -20.0; // Minimum output limit
        double max_output_ = 20.0;  // Maximum output limit

    public:

        PIDController(
            double kp, double ki, double kd, 
            double min_output, double max_output
        ) : kp_(kp), ki_(ki), kd_(kd), prev_error_(0.0), integral_(0.0), min_output_(min_output), max_output_(max_output ) {} 

        double update(double target_pos, double current_pos, double current_vel, double dt, double target_vel = 0.0) {

            const double position_error = target_pos - current_pos;
            const double velocity_error = target_vel - current_vel;

            const double P = kp_ * position_error;
            const double D = kd_ * velocity_error;

            const double candidate_integral = integral_ + position_error * dt;
            const double candidate_output = P + ki_ * candidate_integral + D;

            // Conditional integration to prevent windup
            if (
                (candidate_output >= min_output_ && candidate_output <= max_output_) ||
                (candidate_output > max_output_ && position_error < 0.0) ||
                (candidate_output < min_output_ && position_error > 0.0)
            ) {
                integral_ = candidate_integral;
            }


            const double I = ki_ * integral_;

            const double clamped_output = std::clamp(P + I + D, min_output_, max_output_);

            prev_error_ = position_error;

            return clamped_output;
        }
};
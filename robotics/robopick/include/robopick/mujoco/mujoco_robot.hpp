#pragma once
#include "robopick/robot/robot_interface.hpp"
#include "robopick/mujoco/simulator.hpp"
#include <iosfwd>

namespace robopick {
// Non-owning, single-threaded adapter. Simulation must outlive this object.
// Stepping is owned by the application, not the robot interface.
class MuJoCoRobot final : public RobotInterface {
public:
    explicit MuJoCoRobot(Simulation& simulation);
    MuJoCoRobot(const MuJoCoRobot&) = delete;
    MuJoCoRobot& operator=(const MuJoCoRobot&) = delete;
    RobotState read() const override;
    const RobotLimits& limits() const noexcept override { return limits_; }
    void write(const RobotCommand& command) override;
    void reset() override;
    void hold() override;
    void inspect(std::ostream& out) const;
private:
    struct JointBinding { int joint{}; int qpos{}; int dof{}; };
    Simulation& simulation_;
    std::array<JointBinding, kArmDof> arm_{};
    std::array<JointBinding, 2> fingers_{};
    std::array<int, kArmDof> actuators_{};
    int gripper_actuator_{};
    Range gripper_control_{};
    RobotLimits limits_{};
};
}  // namespace robopick

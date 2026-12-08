#include "robopick/mujoco/mujoco_robot.hpp"
#include <algorithm>
#include <cmath>
#include <ostream>
#include <stdexcept>
#include <string>

namespace robopick {
namespace {
int named(const mjModel& model, int type, const std::string& name) {
    const int id = mj_name2id(&model, type, name.c_str());
    if (id < 0) throw std::runtime_error("Required Panda element missing: " + name);
    return id;
}
Range range_of(const mjtNum* values) {
    Range r{values[0], values[1]};
    if (!std::isfinite(r.min) || !std::isfinite(r.max) || r.min >= r.max)
        throw std::runtime_error("Invalid Panda range");
    return r;
}
bool near(double a, double b) { return std::abs(a - b) < 1e-8; }
}  // namespace

MuJoCoRobot::MuJoCoRobot(Simulation& simulation) : simulation_(simulation) {
    const auto& m = simulation_.model();
    auto bind = [&](const std::string& name, int type) {
        const int j = named(m, mjOBJ_JOINT, name);
        if (m.jnt_type[j] != type || !m.jnt_limited[j])
            throw std::runtime_error("Unexpected Panda joint type or limits: " + name);
        return JointBinding{j, m.jnt_qposadr[j], m.jnt_dofadr[j]};
    };
    auto ctrl_range = [&](int id) {
        if (!m.actuator_ctrllimited[id]) throw std::runtime_error("Expected limited Panda actuator");
        return range_of(m.actuator_ctrlrange + 2*id);
    };
    for (std::size_t i = 0; i < kArmDof; ++i) {
        const auto suffix = std::to_string(i + 1);
        arm_[i] = bind("joint" + suffix, mjJNT_HINGE);
        const int a = named(m, mjOBJ_ACTUATOR, "actuator" + suffix);
        actuators_[i] = a;
        if (m.actuator_trntype[a] != mjTRN_JOINT || m.actuator_trnid[2*a] != arm_[i].joint ||
            !near(m.actuator_gear[6*a], 1.0) || m.actuator_dyntype[a] != mjDYN_NONE ||
            m.actuator_gaintype[a] != mjGAIN_FIXED || m.actuator_biastype[a] != mjBIAS_AFFINE ||
            m.actuator_gainprm[mjNGAIN*a] <= 0 || !near(m.actuator_biasprm[mjNBIAS*a], 0.0) ||
            !near(m.actuator_biasprm[mjNBIAS*a+1], -m.actuator_gainprm[mjNGAIN*a]))
            throw std::runtime_error("Unexpected Panda position actuator: actuator" + suffix);
        const auto joint = range_of(m.jnt_range + 2*arm_[i].joint);
        const auto ctrl = ctrl_range(a);
        limits_.position_rad[i] = {std::max(joint.min, ctrl.min), std::min(joint.max, ctrl.max)};
        if (limits_.position_rad[i].min >= limits_.position_rad[i].max)
            throw std::runtime_error("Panda joint/control limits do not overlap");
    }
    for (std::size_t i = 0; i < fingers_.size(); ++i) {
        fingers_[i] = bind("finger_joint" + std::to_string(i + 1), mjJNT_SLIDE);
        const auto r = range_of(m.jnt_range + 2*fingers_[i].joint);
        if (!near(r.min, 0.0) || !near(r.max, 0.04))
            throw std::runtime_error("Expected Panda finger stroke of 0.04 m");
        limits_.gripper_width_m.min += r.min;
        limits_.gripper_width_m.max += r.max;
    }
    gripper_actuator_ = named(m, mjOBJ_ACTUATOR, "actuator8");
    const int a = gripper_actuator_;
    const int tendon = named(m, mjOBJ_TENDON, "split");
    gripper_control_ = ctrl_range(a);
    if (m.actuator_trntype[a] != mjTRN_TENDON || m.actuator_trnid[2*a] != tendon ||
        !near(gripper_control_.min, 0.0) || !near(gripper_control_.max, 255.0))
        throw std::runtime_error("Unexpected Panda gripper actuator; expected split tendon and 0..255 control");
}

RobotState MuJoCoRobot::read() const {
    const auto& d = simulation_.data();
    RobotState state;
    state.time_s = d.time;
    for (std::size_t i = 0; i < kArmDof; ++i) {
        state.position_rad[i] = d.qpos[arm_[i].qpos];
        state.velocity_rad_s[i] = d.qvel[arm_[i].dof];
    }
    for (std::size_t i = 0; i < fingers_.size(); ++i) {
        state.finger_position_m[i] = d.qpos[fingers_[i].qpos];
        state.finger_velocity_m_s[i] = d.qvel[fingers_[i].dof];
        state.gripper_width_m += state.finger_position_m[i];
    }
    return state;
}

void MuJoCoRobot::write(const RobotCommand& command) {
    validate_command(command, limits_);
    const auto width = limits_.gripper_width_m;
    const double fraction = (command.gripper_width_m - width.min) / (width.max - width.min);
    auto& d = simulation_.data();
    for (std::size_t i = 0; i < kArmDof; ++i) d.ctrl[actuators_[i]] = command.position_rad[i];
    d.ctrl[gripper_actuator_] = gripper_control_.min + fraction * (gripper_control_.max - gripper_control_.min);
}
void MuJoCoRobot::reset() { simulation_.reset(); }
void MuJoCoRobot::hold() { write(hold_command(read(), limits_)); }
void MuJoCoRobot::inspect(std::ostream& out) const {
    const auto state = read();
    out << "\n=== Panda robot abstraction ===\nArm DOF: " << kArmDof << '\n';
    for (std::size_t i = 0; i < kArmDof; ++i)
        out << "joint" << i + 1 << ": qpos=" << arm_[i].qpos << " dof=" << arm_[i].dof
            << " actuator=" << actuators_[i] << " position=" << state.position_rad[i]
            << " rad limits=[" << limits_.position_rad[i].min << ", " << limits_.position_rad[i].max << "]\n";
    out << "Gripper width: " << state.gripper_width_m << " m; limits=["
        << limits_.gripper_width_m.min << ", " << limits_.gripper_width_m.max << "] m\n";
}
}  // namespace robopick

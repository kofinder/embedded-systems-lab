#include "robopick/mujoco/simulator.hpp"

#include <cmath>
#include <initializer_list>
#include <ostream>
#include <stdexcept>
#include <string>

namespace robopick {

void ModelDeleter::operator()(mjModel* model) const noexcept { mj_deleteModel(model); }
void DataDeleter::operator()(mjData* data) const noexcept { mj_deleteData(data); }

Simulation::Simulation(const std::filesystem::path& model_path) {
    if (mj_version() != mjVERSION_HEADER) {
        throw std::runtime_error("MuJoCo header/runtime version mismatch");
    }
    if (!std::filesystem::is_regular_file(model_path)) {
        throw std::runtime_error("Model not found: " + model_path.string() + ". Run make generate.");
    }
    char error[2048]{};
    model_.reset(mj_loadXML(model_path.c_str(), nullptr, error, sizeof(error)));
    if (!model_) throw std::runtime_error(std::string("MJCF load failed: ") + error);
    data_.reset(mj_makeData(model_.get()));
    if (!data_) throw std::runtime_error("Cannot allocate MuJoCo state");
    reset();
}

void Simulation::reset() {
    const int home = mj_name2id(model_.get(), mjOBJ_KEY, "home");
    if (home >= 0) mj_resetDataKeyframe(model_.get(), data_.get(), home);
    else mj_resetData(model_.get(), data_.get());
    mj_forward(model_.get(), data_.get());
}

void Simulation::step(std::size_t count) {
    for (std::size_t i = 0; i < count; ++i) {
        const auto before = data_->time;
        const auto bad_position = data_->warning[mjWARN_BADQPOS].number;
        const auto bad_velocity = data_->warning[mjWARN_BADQVEL].number;
        const auto bad_acceleration = data_->warning[mjWARN_BADQACC].number;
        mj_step(model_.get(), data_.get());
        if (!finite() || data_->time <= before ||
            data_->warning[mjWARN_BADQPOS].number != bad_position ||
            data_->warning[mjWARN_BADQVEL].number != bad_velocity ||
            data_->warning[mjWARN_BADQACC].number != bad_acceleration) {
            throw std::runtime_error("MuJoCo physics step failed or reset after instability");
        }
    }
}

bool Simulation::finite() const {
    for (int i = 0; i < model_->nq; ++i) if (!std::isfinite(data_->qpos[i])) return false;
    for (int i = 0; i < model_->nv; ++i) {
        if (!std::isfinite(data_->qvel[i]) || !std::isfinite(data_->qacc[i])) return false;
    }
    return std::isfinite(data_->time);
}

void Simulation::inspect(std::ostream& out) const {
    out << "=== RoboPick model inspection ===\n"
        << "MuJoCo: " << mj_versionString() << '\n'
        << "Bodies: " << model_->nbody << '\n'
        << "Joints: " << model_->njnt << '\n'
        << "Actuators: " << model_->nu << '\n'
        << "Sensors: " << model_->nsensor << '\n'
        << "Cameras: " << model_->ncam << '\n'
        << "nq: " << model_->nq << '\n'
        << "nv: " << model_->nv << '\n'
        << "Timestep: " << model_->opt.timestep << " s\n";
    auto name = [this](int type, int id) {
        const char* value = mj_id2name(model_.get(), type, id);
        return value ? value : "(unnamed)";
    };
    out << "\nJoints (qpos / velocity address):\n";
    for (int i = 0; i < model_->njnt; ++i) {
        out << '[' << i << "] " << name(mjOBJ_JOINT, i)
            << "  " << model_->jnt_qposadr[i] << " / " << model_->jnt_dofadr[i] << '\n';
    }
    out << "\nCameras:\n";
    for (int i = 0; i < model_->ncam; ++i)
        out << '[' << i << "] " << name(mjOBJ_CAMERA, i) << '\n';
    out << "\nTask objects (world xyz):\n";
    for (const char* body : {"red_cube", "green_cube", "blue_cube"}) {
        const int id = mj_name2id(model_.get(), mjOBJ_BODY, body);
        if (id >= 0) {
            const mjtNum* p = data_->xpos + 3 * id;
            out << body << ": " << p[0] << ' ' << p[1] << ' ' << p[2] << '\n';
        }
    }
    out << "\nActuators (initial control):\n";
    for (int i = 0; i < model_->nu; ++i) {
        out << '[' << i << "] " << name(mjOBJ_ACTUATOR, i) << "  " << data_->ctrl[i] << '\n';
    }
}

}  // namespace robopick

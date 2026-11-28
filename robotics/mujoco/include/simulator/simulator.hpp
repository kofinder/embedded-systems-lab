#pragma once

#include <mujoco/mujoco.h>
#include <memory>
#include <stdexcept>
#include <string>

namespace simulator {

class Simulator {
    using ModelOwner = std::unique_ptr<mjModel, decltype(&mj_deleteModel)>;
    using DataOwner = std::unique_ptr<mjData, decltype(&mj_deleteData)>;

    static ModelOwner load(const std::string& path) {
        char error[2048]{};
        ModelOwner model{mj_loadXML(path.c_str(), nullptr, error, sizeof(error)), mj_deleteModel};
        if (!model) {
            throw std::runtime_error("MJCF load error for " + path + ": " + error);
        }
        return model;
    }

    // Reverse destruction order releases the data before the model.
    ModelOwner model_;
    DataOwner data_;

public:
    // Borrowed handles for direct calls to the MuJoCo C API.
    mjModel* const m;
    mjData* const d;

    explicit Simulator(const std::string& path)
        : model_(load(path)),
          data_(mj_makeData(model_.get()), mj_deleteData),
          m(model_.get()), d(data_.get()) {
        if (!d) {
            throw std::runtime_error("mj_makeData failed for " + path);
        }
    }

    ~Simulator() = default;
    Simulator(const Simulator&) = delete;
    Simulator& operator=(const Simulator&) = delete;
    Simulator(Simulator&&) = delete;
    Simulator& operator=(Simulator&&) = delete;

    int joint(const char* name) const { return lookup(mjOBJ_JOINT, name, "Joint"); }
    int motor(const char* name) const { return lookup(mjOBJ_ACTUATOR, name, "Actuator"); }
    int body(const char* name) const { return lookup(mjOBJ_BODY, name, "Body"); }
    int site(const char* name) const { return lookup(mjOBJ_SITE, name, "Site"); }
    int sensor(const char* name) const { return lookup(mjOBJ_SENSOR, name, "Sensor"); }

    int qadr(const char* name) const { return m->jnt_qposadr[joint(name)]; }
    int vadr(const char* name) const { return m->jnt_dofadr[joint(name)]; }
    // Multi-DOF joints return their first scalar component.
    double pos(const char* name) const { return d->qpos[qadr(name)]; }
    double vel(const char* name) const { return d->qvel[vadr(name)]; }

    void forward() { mj_forward(m, d); }
    void step() { mj_step(m, d); }
    void reset() { mj_resetData(m, d); }

private:
    int lookup(mjtObj type, const char* name, const char* label) const {
        if (!name) {
            throw std::invalid_argument(std::string(label) + " name is null");
        }
        const int id = mj_name2id(m, type, name);
        if (id < 0) {
            throw std::runtime_error(std::string(label) + " not found: " + name);
        }
        return id;
    }
};

} // namespace simulator

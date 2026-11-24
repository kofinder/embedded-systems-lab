#pragma once
#include <mujoco/mujoco.h>
#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

namespace lesson {
struct Simulation {
  mjModel* m = nullptr;
  mjData* d = nullptr;

  explicit Simulation(const std::string& model_path) {
    char error[2048] = {};
    m = mj_loadXML(model_path.c_str(), nullptr, error, sizeof(error));
    if (!m) throw std::runtime_error(std::string("MJCF load error: ") + error);
    d = mj_makeData(m);
    if (!d) {
      mj_deleteModel(m);
      m = nullptr;
      throw std::runtime_error("mj_makeData failed");
    }
  }
  Simulation(const Simulation&) = delete;
  Simulation& operator=(const Simulation&) = delete;
  ~Simulation() { if (d) mj_deleteData(d); if (m) mj_deleteModel(m); }

  int joint(const char* name) const {
    int id = mj_name2id(m, mjOBJ_JOINT, name);
    if (id < 0) throw std::runtime_error(std::string("Joint not found: ") + name);
    return id;
  }
  int motor(const char* name) const {
    int id = mj_name2id(m, mjOBJ_ACTUATOR, name);
    if (id < 0) throw std::runtime_error(std::string("Actuator not found: ") + name);
    return id;
  }
  int body(const char* name) const {
    int id = mj_name2id(m, mjOBJ_BODY, name);
    if (id < 0) throw std::runtime_error(std::string("Body not found: ") + name);
    return id;
  }
  int site(const char* name) const {
    int id = mj_name2id(m, mjOBJ_SITE, name);
    if (id < 0) throw std::runtime_error(std::string("Site not found: ") + name);
    return id;
  }
  int sensor(const char* name) const {
    int id = mj_name2id(m, mjOBJ_SENSOR, name);
    if (id < 0) throw std::runtime_error(std::string("Sensor not found: ") + name);
    return id;
  }
  int qadr(const char* name) const { return m->jnt_qposadr[joint(name)]; }
  int vadr(const char* name) const { return m->jnt_dofadr[joint(name)]; }
  double pos(const char* name) const { return d->qpos[qadr(name)]; }
  double vel(const char* name) const { return d->qvel[vadr(name)]; }
  void forward() { mj_forward(m, d); }
  void step() { mj_step(m, d); }
  void reset() { mj_resetData(m, d); }
};
inline double clamp(double value, double low, double high) { return std::clamp(value, low, high); }
inline std::string path_from_args(int argc, char** argv) {
  if (argc < 2) throw std::runtime_error("Usage: lesson model.xml [optional-command]");
  return argv[1];
}
inline void banner(const char* title, const Simulation& sim) {
  std::cout << "=== " << title << " ===\n"
            << "MuJoCo " << mj_versionString()
            << " | joints=" << sim.m->njnt
            << " actuators=" << sim.m->nu
            << " timestep=" << sim.m->opt.timestep << "s\n";
}
inline void tick(const Simulation& sim, int i, int every = 250) {
  if (i % every == 0) std::cout << "t=" << std::fixed << std::setprecision(2) << sim.d->time << " ";
}
inline std::ofstream csv(const std::string& name, const char* header) {
  std::filesystem::create_directories("output");
  std::ofstream f("output/" + name);
  if (!f) throw std::runtime_error("Cannot open output/" + name);
  f << header << '\n';
  return f;
}
}

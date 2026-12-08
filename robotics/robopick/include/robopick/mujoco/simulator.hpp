#pragma once

#include <mujoco/mujoco.h>
#include <cstddef>
#include <filesystem>
#include <iosfwd>
#include <memory>

namespace robopick {

struct ModelDeleter {
    void operator()(mjModel* model) const noexcept;
};
struct DataDeleter {
    void operator()(mjData* data) const noexcept;
};

// Owns the MuJoCo model and state. Data is destroyed before its model.
class Simulation {
public:
    explicit Simulation(const std::filesystem::path& model_path);
    Simulation(const Simulation&) = delete;
    Simulation& operator=(const Simulation&) = delete;

    void reset();
    void step(std::size_t count = 1);
    bool finite() const;
    void inspect(std::ostream& out) const;

    const mjModel& model() const noexcept { return *model_; }
    const mjData& data() const noexcept { return *data_; }
    mjData& data() noexcept { return *data_; }

private:
    std::unique_ptr<mjModel, ModelDeleter> model_;
    std::unique_ptr<mjData, DataDeleter> data_;
};

}  // namespace robopick

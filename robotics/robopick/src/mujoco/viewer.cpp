#include "robopick/mujoco/viewer.hpp"
#include "robopick/mujoco/simulator.hpp"

#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <algorithm>
#include <iostream>
#include <memory>
#include <stdexcept>

namespace robopick {
namespace {
struct GlfwSession {
    GlfwSession() {
        if (!glfwInit()) throw std::runtime_error("GLFW initialization failed. A desktop display is required.");
    }
    ~GlfwSession() { glfwTerminate(); }
};

struct RenderResources {
    mjvCamera camera{};
    mjvOption options{};
    mjvScene scene{};
    mjrContext context{};
    explicit RenderResources(const mjModel& model) {
        mjv_defaultCamera(&camera);
        mjv_defaultFreeCamera(&model, &camera);
        mjv_defaultOption(&options);
        mjv_defaultScene(&scene);
        mjr_defaultContext(&context);
        mjv_makeScene(&model, &scene, 2000);
        mjr_makeContext(&model, &context, mjFONTSCALE_150);
    }
    ~RenderResources() { mjr_freeContext(&context); mjv_freeScene(&scene); }
};

struct Interaction {
    Simulation& simulation;
    RenderResources& render;
    bool paused = false;
    double x = 0.0, y = 0.0;
};

Interaction& interaction(GLFWwindow* window) {
    return *static_cast<Interaction*>(glfwGetWindowUserPointer(window));
}

void key(GLFWwindow* window, int keycode, int, int action, int) {
    if (action != GLFW_PRESS) return;
    auto& state = interaction(window);
    if (keycode == GLFW_KEY_ESCAPE) glfwSetWindowShouldClose(window, GLFW_TRUE);
    else if (keycode == GLFW_KEY_SPACE) state.paused = !state.paused;
    else if (keycode == GLFW_KEY_R) state.simulation.reset();
    else if (keycode == GLFW_KEY_C) {
        auto& camera = state.render.camera;
        if (camera.type == mjCAMERA_FIXED) {
            camera.type = mjCAMERA_FREE;
        } else {
            const int id = mj_name2id(&state.simulation.model(), mjOBJ_CAMERA, "overview_rgb");
            if (id >= 0) {
                camera.fixedcamid = id;
                camera.type = mjCAMERA_FIXED;
            }
        }
    }
}

void mouse_button(GLFWwindow* window, int, int, int) {
    auto& state = interaction(window);
    glfwGetCursorPos(window, &state.x, &state.y);
}

void mouse_move(GLFWwindow* window, double x, double y) {
    auto& state = interaction(window);
    const double dx = x - state.x, dy = y - state.y;
    state.x = x;
    state.y = y;
    const bool left = glfwGetMouseButton(window, GLFW_MOUSE_BUTTON_LEFT) == GLFW_PRESS;
    const bool right = glfwGetMouseButton(window, GLFW_MOUSE_BUTTON_RIGHT) == GLFW_PRESS;
    const bool middle = glfwGetMouseButton(window, GLFW_MOUSE_BUTTON_MIDDLE) == GLFW_PRESS;
    if ((!left && !right && !middle) || state.render.camera.type == mjCAMERA_FIXED) return;
    int width = 0, height = 0;
    glfwGetWindowSize(window, &width, &height);
    if (height <= 0) return;
    const bool shift = glfwGetKey(window, GLFW_KEY_LEFT_SHIFT) == GLFW_PRESS ||
                       glfwGetKey(window, GLFW_KEY_RIGHT_SHIFT) == GLFW_PRESS;
    const mjtMouse action = right ? (shift ? mjMOUSE_MOVE_H : mjMOUSE_MOVE_V)
                          : left ? (shift ? mjMOUSE_ROTATE_H : mjMOUSE_ROTATE_V)
                                 : mjMOUSE_ZOOM;
    mjv_moveCamera(&state.simulation.model(), action, dx / height, dy / height,
                   &state.render.scene, &state.render.camera);
}

void scroll(GLFWwindow* window, double, double y) {
    auto& state = interaction(window);
    if (state.render.camera.type == mjCAMERA_FIXED) return;
    mjv_moveCamera(&state.simulation.model(), mjMOUSE_ZOOM, 0, -0.05 * y,
                   &state.render.scene, &state.render.camera);
}
}  // namespace

void run_viewer(Simulation& simulation) {
    GlfwSession glfw;
    std::unique_ptr<GLFWwindow, decltype(&glfwDestroyWindow)> window(
        glfwCreateWindow(1280, 800, "RoboPick | MuJoCo", nullptr, nullptr), glfwDestroyWindow);
    if (!window) throw std::runtime_error("Cannot create GLFW window / OpenGL context");
    glfwMakeContextCurrent(window.get());
    glfwSwapInterval(1);
    RenderResources render(simulation.model());
    Interaction state{simulation, render};
    glfwSetWindowUserPointer(window.get(), &state);
    glfwSetKeyCallback(window.get(), key);
    glfwSetMouseButtonCallback(window.get(), mouse_button);
    glfwSetCursorPosCallback(window.get(), mouse_move);
    glfwSetScrollCallback(window.get(), scroll);
    glfwGetCursorPos(window.get(), &state.x, &state.y);
    std::cout << "RoboPick viewer: Space pause/resume | R reset | C toggle RGB camera | Esc exit\n";

    // Advance simulation using elapsed wall time, with a cap to avoid catch-up spirals.
    double previous = glfwGetTime(), accumulator = 0.0;
    const double dt = simulation.model().opt.timestep;
    if (dt <= 0) throw std::runtime_error("Invalid simulation timestep");
    while (!glfwWindowShouldClose(window.get())) {
        glfwPollEvents();
        const double now = glfwGetTime();
        if (state.paused) accumulator = 0.0;
        else accumulator += std::clamp(now - previous, 0.0, 0.1);
        previous = now;
        while (accumulator >= dt) {
            simulation.step();
            accumulator -= dt;
        }
        if (!simulation.finite()) throw std::runtime_error("Non-finite simulation state");
        int width = 0, height = 0;
        glfwGetFramebufferSize(window.get(), &width, &height);
        if (width <= 0 || height <= 0) { glfwWaitEventsTimeout(0.02); continue; }
        const mjrRect viewport{0, 0, width, height};
        mjv_updateScene(&simulation.model(), &simulation.data(), &render.options, nullptr,
                        &render.camera, mjCAT_ALL, &render.scene);
        mjr_render(viewport, &render.scene, &render.context);
        glfwSwapBuffers(window.get());
    }
}
}  // namespace robopick

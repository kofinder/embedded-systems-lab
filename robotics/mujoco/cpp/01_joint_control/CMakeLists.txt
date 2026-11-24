
cmake_minimum_required(VERSION 3.20)

project(robot_joint_control LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(MUJOCO_PKG "" CACHE PATH
    "MuJoCo Python package directory")

if(NOT EXISTS
   "${MUJOCO_PKG}/include/mujoco/mujoco.h")
    message(FATAL_ERROR
        "MuJoCo headers not found")
endif()

set(MUJOCO_LIBRARY
    "${MUJOCO_PKG}/libmujoco.so.4.0.1")

if(NOT EXISTS "${MUJOCO_LIBRARY}")
    message(FATAL_ERROR
        "MuJoCo native library not found")
endif()

add_executable(robot_sim main.cpp)

target_include_directories(robot_sim PRIVATE
    "${MUJOCO_PKG}/include"
)

target_link_libraries(robot_sim PRIVATE
    "${MUJOCO_LIBRARY}"
)

set_target_properties(robot_sim PROPERTIES
    BUILD_RPATH "${MUJOCO_PKG}"
)

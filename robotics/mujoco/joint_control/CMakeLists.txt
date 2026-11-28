cmake_minimum_required(VERSION 3.20)
project(robot_joint_control LANGUAGES CXX)

set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(NOT TARGET simulator::simulator)
    add_subdirectory(../include/simulator simulator-build)
endif()
add_executable(robot_sim src/main.cpp)
target_link_libraries(robot_sim PRIVATE simulator::simulator)

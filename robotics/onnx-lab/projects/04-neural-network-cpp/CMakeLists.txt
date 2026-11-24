cmake_minimum_required(VERSION 3.20)
project(xor_train LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
add_executable(xor_train src/main.cpp)
target_compile_options(xor_train PRIVATE -Wall -Wextra -Wpedantic)


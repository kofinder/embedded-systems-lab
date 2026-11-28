cmake_minimum_required(VERSION 3.20)
project(simulator LANGUAGES CXX)

set(MUJOCO_PKG "" CACHE PATH "MuJoCo wheel or native release directory")
if(NOT MUJOCO_PKG)
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    execute_process(
        COMMAND "${Python3_EXECUTABLE}" -c
                "import importlib.util, pathlib; print(pathlib.Path(importlib.util.find_spec('mujoco').origin).parent)"
        OUTPUT_VARIABLE MUJOCO_PKG
        OUTPUT_STRIP_TRAILING_WHITESPACE
        RESULT_VARIABLE lookup_status
    )
    if(NOT lookup_status EQUAL 0)
        message(FATAL_ERROR "Select the MuJoCo venv with -DPython3_EXECUTABLE=... or pass -DMUJOCO_PKG=...")
    endif()
endif()

if(NOT EXISTS "${MUJOCO_PKG}/include/mujoco/mujoco.h")
    message(FATAL_ERROR "Missing MuJoCo header under ${MUJOCO_PKG}/include")
endif()
file(GLOB mujoco_libraries
    "${MUJOCO_PKG}/libmujoco.so.*" "${MUJOCO_PKG}/lib/libmujoco.so.*")
list(SORT mujoco_libraries COMPARE NATURAL ORDER DESCENDING)
if(EXISTS "${MUJOCO_PKG}/libmujoco.so")
    set(mujoco_library "${MUJOCO_PKG}/libmujoco.so")
elseif(EXISTS "${MUJOCO_PKG}/lib/libmujoco.so")
    set(mujoco_library "${MUJOCO_PKG}/lib/libmujoco.so")
elseif(mujoco_libraries)
    list(GET mujoco_libraries 0 mujoco_library)
else()
    message(FATAL_ERROR "Missing MuJoCo shared library under ${MUJOCO_PKG} or its lib/ directory")
endif()

add_library(simulator_mujoco SHARED IMPORTED GLOBAL)
set_target_properties(simulator_mujoco PROPERTIES
    IMPORTED_LOCATION "${mujoco_library}"
    INTERFACE_INCLUDE_DIRECTORIES "${MUJOCO_PKG}/include"
)
add_library(simulator INTERFACE)
add_library(simulator::simulator ALIAS simulator)
target_compile_features(simulator INTERFACE cxx_std_17)
target_include_directories(simulator INTERFACE "${CMAKE_CURRENT_LIST_DIR}/..")
target_link_libraries(simulator INTERFACE simulator_mujoco)


cmake_minimum_required(VERSION 3.20)

project(
    ONNXLinearModel
    VERSION 1.0.0
    LANGUAGES CXX
)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

set(
    CMAKE_EXPORT_COMPILE_COMMANDS ON
)

# ONNX Runtime installation
set(
    ONNXRUNTIME_ROOT
    "$ENV{ONNXRUNTIME_ROOT}"
    CACHE PATH
    "ONNX Runtime installation directory"
)

if(NOT EXISTS
    "${ONNXRUNTIME_ROOT}/include/onnxruntime_cxx_api.h"
)
    message(FATAL_ERROR
        "ONNX Runtime headers not found. "
        "Check ONNXRUNTIME_ROOT."
    )
endif()

# Find headers
find_path(
    ORT_INCLUDE_DIR
    NAMES onnxruntime_cxx_api.h
    PATHS "${ONNXRUNTIME_ROOT}/include"
    NO_DEFAULT_PATH
    REQUIRED
)

# Find shared library
find_library(
    ORT_LIBRARY
    NAMES onnxruntime
    PATHS "${ONNXRUNTIME_ROOT}/lib"
    NO_DEFAULT_PATH
    REQUIRED
)

# Imported library target
add_library(
    ONNXRuntime::ONNXRuntime
    SHARED IMPORTED
)

set_target_properties(
    ONNXRuntime::ONNXRuntime
    PROPERTIES
    IMPORTED_LOCATION "${ORT_LIBRARY}"
    INTERFACE_INCLUDE_DIRECTORIES "${ORT_INCLUDE_DIR}"
)

# Application
add_executable(
    onnx_linear
    src/main.cpp
)

target_link_libraries(
    onnx_linear
    PRIVATE
    ONNXRuntime::ONNXRuntime
)

target_compile_options(
    onnx_linear
    PRIVATE
    -Wall
    -Wextra
    -Wpedantic
)

set_target_properties(
    onnx_linear
    PROPERTIES
    BUILD_RPATH "${ONNXRUNTIME_ROOT}/lib"
)

message(STATUS
    "ONNX Runtime: ${ONNXRUNTIME_ROOT}"
)

message(STATUS
    "ONNX Headers: ${ORT_INCLUDE_DIR}"
)

message(STATUS
    "ONNX Library: ${ORT_LIBRARY}"
)

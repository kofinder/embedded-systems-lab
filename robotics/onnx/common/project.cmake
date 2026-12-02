# Shared native inference build, included after project().
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Default matches a conventional SDK installation in robotics/third_party.
set(ONNXRUNTIME_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../third_party/onnxruntime"
    CACHE PATH "Root of the ONNX Runtime C++ SDK")
find_path(ONNXRUNTIME_INCLUDE_DIR onnxruntime_cxx_api.h
    HINTS "${ONNXRUNTIME_ROOT}/include"
    PATH_SUFFIXES onnxruntime onnxruntime/core/session
    NO_DEFAULT_PATH)
find_library(ONNXRUNTIME_LIBRARY NAMES onnxruntime
    HINTS "${ONNXRUNTIME_ROOT}/lib" "${ONNXRUNTIME_ROOT}/lib64"
    NO_DEFAULT_PATH)
if(NOT ONNXRUNTIME_INCLUDE_DIR OR NOT ONNXRUNTIME_LIBRARY)
    message(FATAL_ERROR "ONNX Runtime SDK not found. Set -DONNXRUNTIME_ROOT=/path/to/sdk (include/ and lib/).")
endif()

set(LAB_TARGET "${LAB_NAME}_demo")
add_executable(${LAB_TARGET} src/main.cpp)
target_include_directories(${LAB_TARGET} PRIVATE "${ONNXRUNTIME_INCLUDE_DIR}")
target_link_libraries(${LAB_TARGET} PRIVATE "${ONNXRUNTIME_LIBRARY}")
get_filename_component(ORT_LIB_DIR "${ONNXRUNTIME_LIBRARY}" DIRECTORY)
set_target_properties(${LAB_TARGET} PROPERTIES BUILD_RPATH "${ORT_LIB_DIR}")

include(CTest)
if(BUILD_TESTING)
    add_test(NAME ${LAB_NAME}_inference COMMAND ${LAB_TARGET} "${CMAKE_CURRENT_SOURCE_DIR}/model/${LAB_NAME}.onnx")
endif()

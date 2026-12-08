include_guard(GLOBAL)

# Keep discovery restricted to the selected workspace SDK.
if(NOT IS_DIRECTORY "${MUJOCO_ROOT}")
    message(FATAL_ERROR "MuJoCo SDK directory missing: ${MUJOCO_ROOT}. Run make setup first.")
endif()

# Clear cached paths if the SDK changes or cached files disappear.
if(NOT "${MUJOCO_ROOT}" STREQUAL "${ROBOPICK_PREVIOUS_SDK}"
   OR NOT EXISTS "${MUJOCO_INCLUDE_DIR}/mujoco/mujoco.h"
   OR NOT EXISTS "${MUJOCO_LIBRARY}")
    unset(MUJOCO_INCLUDE_DIR CACHE)
    unset(MUJOCO_LIBRARY CACHE)
    set(ROBOPICK_PREVIOUS_SDK "${MUJOCO_ROOT}" CACHE INTERNAL "Last SDK directory" FORCE)
endif()

find_path(MUJOCO_INCLUDE_DIR NAMES mujoco/mujoco.h
    PATHS "${MUJOCO_ROOT}/include" NO_DEFAULT_PATH NO_CMAKE_FIND_ROOT_PATH)
find_library(MUJOCO_LIBRARY NAMES mujoco
    PATHS "${MUJOCO_ROOT}/lib" "${MUJOCO_ROOT}/lib64" "${MUJOCO_ROOT}/bin"
    NO_DEFAULT_PATH NO_CMAKE_FIND_ROOT_PATH)

if(NOT MUJOCO_INCLUDE_DIR OR NOT MUJOCO_LIBRARY)
    message(FATAL_ERROR "Incomplete MuJoCo SDK at ${MUJOCO_ROOT}. Run make setup first.")
endif()

add_library(mujoco::mujoco SHARED IMPORTED GLOBAL)
set_target_properties(mujoco::mujoco PROPERTIES
    IMPORTED_LOCATION "${MUJOCO_LIBRARY}"
    INTERFACE_INCLUDE_DIRECTORIES "${MUJOCO_INCLUDE_DIR}")

message(STATUS "MuJoCo SDK: ${MUJOCO_ROOT}")
message(STATUS "MuJoCo headers: ${MUJOCO_INCLUDE_DIR}")
message(STATUS "MuJoCo library: ${MUJOCO_LIBRARY}")

PROJECT_NAME := ros2_integration
include $(dir $(lastword $(MAKEFILE_LIST)))../common/project.mk
.PHONY: ros-build
ros-build:
	cd ros_ws && colcon build --packages-select onnx_perception --cmake-args -DONNXRUNTIME_ROOT="$(abspath $(if $(ONNXRUNTIME_ROOT),$(ONNXRUNTIME_ROOT),../../third_party/onnxruntime))"

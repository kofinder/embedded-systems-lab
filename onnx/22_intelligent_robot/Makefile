PROJECT_NAME := intelligent_robot
include $(dir $(lastword $(MAKEFILE_LIST)))../common/project.mk
export MUJOCO_ROOT

.PHONY: reference
reference:
	$(if $(ONNX_PYTHON),$(ONNX_PYTHON),../../.venvs/onnx/bin/python) src/test_pipeline.py
	$(if $(ONNX_PYTHON),$(ONNX_PYTHON),../../.venvs/onnx/bin/python) src/inference.py --reference
	mkdir -p build
	$(CXX) -std=c++17 -O2 -Wall -Wextra -pedantic -DREFERENCE_ONLY src/main.cpp -o build/capstone_reference
	./build/capstone_reference "$(CURDIR)"
	$(if $(ONNX_PYTHON),$(ONNX_PYTHON),../../.venvs/onnx/bin/python) src/compare_results.py --reference

.DEFAULT_GOAL := help
PROJECT_DIR := $(abspath $(dir $(firstword $(MAKEFILE_LIST))))
COMMON_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
PROJECT_NAME ?= $(notdir $(PROJECT_DIR))
MODE ?= all
LAB_STATUS ?= planned
export PROJECT_DIR PROJECT_NAME LAB_STATUS VLA_PYTHON MODE
.PHONY: setup generate inspect build run clean test help dataset train setup-onnx export
setup generate inspect build clean test dataset train setup-onnx export:
	@bash "$(COMMON_DIR)/scripts/$@.sh"
run:
	@bash "$(COMMON_DIR)/scripts/run.sh" "$(MODE)"
help:
	@printf '%s\n' 'VLA lab: $(PROJECT_NAME) ($(LAB_STATUS))' 'make setup           Create shared VLA venv; install lab dependencies' 'make generate        Create local fixture or initialize tiny_vla weights' 'make inspect         Inspect fixture or weights' 'make build           Build C++ application' 'make run             Run Python and C++' 'make run MODE=python Run Python only' 'make run MODE=cpp    Run C++ only' 'make test            CTest and numerical parity' 'make clean           Remove generated lab artifacts only' 'make dataset / train Available in tiny_vla' 'make setup-onnx / export Optional in tiny_vla, not needed for VLA'

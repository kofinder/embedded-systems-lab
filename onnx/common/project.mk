# Shared ONNX lab commands (GNU Make). Include from each lab Makefile.
.DEFAULT_GOAL := help

# First makefile is the local entry point; last is this shared file.
PROJECT_DIR := $(abspath $(dir $(firstword $(MAKEFILE_LIST))))
COMMON_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
PROJECT_NAME ?= $(shell basename "$(PROJECT_DIR)" | sed -E 's/^[0-9]{2}_//')
MODE ?= all

export PROJECT_DIR PROJECT_NAME
export ONNX_PYTHON ONNXRUNTIME_ROOT

.PHONY: setup generate inspect build run clean test help

setup generate inspect build clean:
	@bash "$(COMMON_DIR)/scripts/$@.sh"

run:
	@bash "$(COMMON_DIR)/scripts/run.sh" "$(MODE)"

test:
	@ctest --test-dir "$(PROJECT_DIR)/build" --output-on-failure

help:
	@printf '%s\n' \
	  'ONNX lab: $(PROJECT_NAME)' \
	  'make setup           Install shared Python dependencies' \
	  'make generate        Generate model/$(PROJECT_NAME).onnx' \
	  'make inspect         Inspect model' \
	  'make build           Build C++ application' \
	  'make run             Run Python and C++ inference' \
	  'make run MODE=python Run Python only' \
	  'make run MODE=cpp    Run C++ only' \
	  'make test            Run CTest' \
	  'make clean           Remove this lab build, model and Python caches'

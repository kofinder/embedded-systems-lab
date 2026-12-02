.DEFAULT_GOAL := help
PROJECT_DIR := $(abspath $(dir $(firstword $(MAKEFILE_LIST))))
COMMON_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
PROJECT_NAME ?= $(notdir $(PROJECT_DIR))
MODE ?= all
PROMPT ?=
export PROJECT_DIR PROJECT_NAME VLM_PYTHON LLAMA_CPP_ROOT LLAMA_MTMD_CLI VLM_IMAGE PROMPT VLM_MODEL VLM_MMPROJ SAMPLE EPOCHS VLM_PYTHON_MODEL MODE
.PHONY: setup generate inspect build run clean test help dataset train download
setup generate inspect build clean test dataset train download:
	@bash "$(COMMON_DIR)/scripts/$@.sh"
run:
	@bash "$(COMMON_DIR)/scripts/run.sh" "$(MODE)"
help:
	@printf '%s\n' 'VLM lab: $(PROJECT_NAME)' 'make setup           Create shared venv if needed; install and check dependencies' 'make dataset         Generate Tiny VLM training/test data' 'make generate        Create fixture or initialize Tiny VLM weights' 'make train           Train Tiny VLM and export native weights' 'make download        Download pretrained weights (vlm_inference)' 'make inspect         Inspect fixture' 'make build           Build C++ application' 'make run             Run Python and C++' 'make run MODE=python Run Python only' 'make run MODE=cpp    Run C++ only' 'make test            Run CTest and offline parity checks' 'make clean           Remove only generated lab artifacts'

.DEFAULT_GOAL := help
PROJECT_DIR := $(abspath $(dir $(firstword $(MAKEFILE_LIST))))
COMMON_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
PROJECT_NAME ?= $(notdir $(PROJECT_DIR))
MODE ?= all
export PROJECT_DIR PROJECT_NAME VLM_ONNX_PYTHON ONNXRUNTIME_ROOT VLM_SOURCE SAMPLE PROMPT
.PHONY: setup generate export inspect build run test clean help
setup generate inspect build test clean:
	@bash "$(COMMON_DIR)/scripts/$@.sh"
export: generate
run:
	@bash "$(COMMON_DIR)/scripts/run.sh" "$(MODE)"
help:
	@printf '%s\n' 'VLM + ONNX lab: $(PROJECT_NAME)' 'make setup     Prepare isolated integration environment' 'make generate  Export existing trained checkpoint (alias: make export)' 'make inspect   Inspect ONNX graph and tensors' 'make build     Build native ONNX Runtime application' 'make run MODE=all|python|cpp SAMPLE=0 PROMPT=color' 'make test      Compare all held-out logits and tokens with PyTorch' 'make clean     Remove only generated integration artifacts'

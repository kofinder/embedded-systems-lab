.DEFAULT_GOAL := help
PROJECT_ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
WORKSPACE_ROOT ?= $(abspath $(PROJECT_ROOT)/../..)
VENVS_DIR ?= $(WORKSPACE_ROOT)/.venvs
THIRD_PARTY_DIR ?= $(WORKSPACE_ROOT)/third_party
MUJOCO_VENV ?= $(VENVS_DIR)/mujoco
PYTHON ?= $(MUJOCO_VENV)/bin/python
MUJOCO_VERSION ?= $(shell "$(PYTHON)" -c 'from importlib.metadata import version; print(version("mujoco"))' 2>/dev/null || printf '3.3.7')
MUJOCO_ROOT ?= $(THIRD_PARTY_DIR)/mujoco-$(MUJOCO_VERSION)
MENAGERIE ?= $(THIRD_PARTY_DIR)/mujoco_menagerie
MODEL ?= $(PROJECT_ROOT)/assets/generated/franka_emika_panda/robopick_scene.xml
BUILD_DIR := $(PROJECT_ROOT)/build
BUILD_TYPE ?= Release
JOBS ?= 4
VIEWER ?= ON
RUN_ARGS ?=

export PROJECT_ROOT WORKSPACE_ROOT VENVS_DIR THIRD_PARTY_DIR MUJOCO_VENV PYTHON MUJOCO_VERSION MUJOCO_ROOT MENAGERIE MODEL BUILD_DIR BUILD_TYPE JOBS VIEWER

.PHONY: help info setup generate inspect run build clean test

setup:
	bash "$(PROJECT_ROOT)/scripts/setup.sh" "$(MUJOCO_ROOT)" "$(MUJOCO_VERSION)" "$(MUJOCO_VENV)" "$(PYTHON)"

generate:
	bash "$(PROJECT_ROOT)/scripts/generate.sh" "$(MENAGERIE)"

build:
	bash "$(PROJECT_ROOT)/scripts/build.sh"

inspect: build
	bash "$(PROJECT_ROOT)/scripts/inspect.sh"

run: build
	bash "$(PROJECT_ROOT)/scripts/run.sh" $(RUN_ARGS)

clean:
	bash "$(PROJECT_ROOT)/scripts/clean.sh"

test: build
	bash "$(PROJECT_ROOT)/scripts/test.sh"

help:
	@echo ""
	@echo "RoboPick - Development Commands"
	@echo "========================================"
	@echo "  make help      Show available commands"
	@echo "  make info      Show resolved dependency paths"
	@echo "  make setup     Prepare dependencies"
	@echo "  make generate  Generate project assets"
	@echo "  make inspect   Inspect robot and models"
	@echo "  make build     Build application"
	@echo "  make run       Run application"
	@echo "  make clean     Clean build artifacts"
	@echo "  make test      Run automated tests"
	@echo "========================================"
	@echo ""
	@echo "Configuration:"
	@echo "  BUILD_TYPE = $(BUILD_TYPE)"
	@echo "  JOBS       = $(JOBS)"
	@echo "  VIEWER     = $(VIEWER)"
	@echo "  RUN_ARGS   = $(RUN_ARGS)"
	@echo ""

info:
	@printf '%s\n' \
	  "PROJECT_ROOT    : $(PROJECT_ROOT)" \
	  "WORKSPACE_ROOT  : $(WORKSPACE_ROOT)" \
	  "VENVS_DIR       : $(VENVS_DIR)" \
	  "THIRD_PARTY_DIR : $(THIRD_PARTY_DIR)" \
	  "MUJOCO_VENV     : $(MUJOCO_VENV)" \
	  "PYTHON          : $(PYTHON)" \
	  "MUJOCO_VERSION  : $(MUJOCO_VERSION)" \
	  "MUJOCO_ROOT     : $(MUJOCO_ROOT)" \
	  "MENAGERIE       : $(MENAGERIE)" \
	  "MODEL           : $(MODEL)" \
	  "BUILD_DIR       : $(BUILD_DIR)" \
	  "BUILD_TYPE      : $(BUILD_TYPE)" \
	  "JOBS            : $(JOBS)" \
	  "VIEWER          : $(VIEWER)"

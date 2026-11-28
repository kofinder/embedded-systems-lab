# Shared commands. Lesson/project Makefiles include ../../Makefile.
WORKSPACE := $(realpath $(dir $(lastword $(MAKEFILE_LIST))))
CURRENT := $(realpath $(CURDIR))
ifneq ($(strip $(PROJECT)),)
ifneq ($(strip $(LESSON)),)
$(error Select either LESSON or PROJECT, not both)
endif
KIND := projects
NAME := $(PROJECT)
else ifneq ($(strip $(LESSON)),)
NAME := $(LESSON)
# Compatibility for the original unnumbered pendulum project.
KIND := $(if $(wildcard $(WORKSPACE)/lessons/$(NAME)/lesson.mk),lessons,$(if $(wildcard $(WORKSPACE)/projects/$(NAME)/lesson.mk),projects,lessons))
else ifneq ($(filter $(WORKSPACE)/projects/%,$(CURRENT)),)
KIND := projects
NAME := $(notdir $(CURRENT))
else ifneq ($(filter $(WORKSPACE)/lessons/%,$(CURRENT)),)
KIND := lessons
NAME := $(notdir $(CURRENT))
else
KIND := lessons
NAME := 03_joint_control
endif

PROJECT_DIR := $(WORKSPACE)/$(KIND)/$(NAME)
RESULTS_DIR ?= $(PROJECT_DIR)/results
PYTHON ?= python3
MODE ?=
PROFILE ?= generic
TEMPLATE ?= 03_joint_control
MODEL ?= models/robot.xml
MENAGERIE_DIR ?= $(WORKSPACE)/third_party/mujoco_menagerie
MENAGERIE_REF ?=
MENAGERIE_SCENE ?=
MODEL_ID ?=
export MENAGERIE_DIR MENAGERIE_REF MENAGERIE_SCENE
MENAGERIE_TOOL := $(WORKSPACE)/tools/scripts/menagerie.py
-include $(PROJECT_DIR)/lesson.mk
OUTPUT ?= $(if $(MODE),$(MODE),simulation).csv
CSV_FILE := $(abspath $(RESULTS_DIR))/$(OUTPUT)
RUNNER := $(WORKSPACE)/tools/scripts/lesson.sh
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := build

.PHONY: build run studio view plot check clean record analyze validate results list new help test doctor test-course
build run studio plot check clean:
	@bash "$(RUNNER)" "$@" "$(KIND)/$(NAME)" "$(MODEL)" "$(MODE)" "$(CSV_FILE)"

view: studio

record:
	@[[ "$(OUTPUT)" =~ ^[a-zA-Z0-9][a-zA-Z0-9_.-]*\.csv$$ ]] || { echo 'OUTPUT must be a simple .csv filename' >&2; exit 2; }; \
	  [[ -f "$(PROJECT_DIR)/lesson.mk" ]] || { echo 'Unknown lesson/project' >&2; exit 2; }; \
	  mkdir -p "$(abspath $(RESULTS_DIR))"; \
	  tmp=$$(mktemp "$(CSV_FILE).XXXXXX"); trap 'rm -f "$$tmp"' EXIT; \
	  bash "$(RUNNER)" run "$(KIND)/$(NAME)" "$(MODEL)" "$(MODE)" "$(CSV_FILE)" | \
	  "$(PYTHON)" "$(WORKSPACE)/tools/scripts/record_csv.py" > "$$tmp"; \
	  mv -- "$$tmp" "$(CSV_FILE)"; echo "Results saved: $(CSV_FILE)"

analyze:
	@"$(PYTHON)" "$(WORKSPACE)/tools/analysis/validate.py" "$(CSV_FILE)" --profile "$(PROFILE)" --mode "$(MODE)"

validate: analyze

results:
	@ls -lh "$(abspath $(RESULTS_DIR))"

list:
	@for group in lessons projects; do printf '%s:\n' "$$group"; \
	  for f in "$(WORKSPACE)/$$group"/*/lesson.mk; do [[ ! -f "$$f" ]] || printf '  %s\n' "$$(basename "$$(dirname "$$f")")"; done; done

new:
	@if [[ -n "$(MODEL_ID)" ]]; then \
	  [[ "$(KIND)" == projects ]] || { echo 'MODEL_ID requires PROJECT=...' >&2; exit 2; }; \
	  "$(PYTHON)" "$(MENAGERIE_TOOL)" create "$(NAME)" "$(MODEL_ID)" "$(TEMPLATE)" --scene "$(MENAGERIE_SCENE)"; \
	else \
	  "$(PYTHON)" "$(WORKSPACE)/tools/scripts/new_lesson.py" "$(WORKSPACE)" "$(KIND)" "$(NAME)" "$(TEMPLATE)"; \
	fi

.PHONY: menagerie-setup menagerie-version menagerie-list menagerie-projects menagerie-scenes model-path inspect
menagerie-setup menagerie-version menagerie-list:
	@"$(PYTHON)" "$(MENAGERIE_TOOL)" $(patsubst menagerie-%,%,$@)

menagerie-projects:
	@"$(PYTHON)" "$(MENAGERIE_TOOL)" create-all

menagerie-scenes:
	@"$(PYTHON)" "$(MENAGERIE_TOOL)" scenes "$(PROJECT_DIR)"

model-path:
	@bash "$(RUNNER)" model-path "$(KIND)/$(NAME)" "$(MODEL)" "$(MODE)" "$(CSV_FILE)"

inspect:
	@test -f "$(PROJECT_DIR)/menagerie.json" || { echo 'inspect is available for Menagerie starters' >&2; exit 2; }
	@bash "$(RUNNER)" run "$(KIND)/$(NAME)" "$(MODEL)" inspect "$(CSV_FILE)"

test:
	@cmake -S "$(WORKSPACE)" -B "$(WORKSPACE)/build/tests" -DBUILD_SIMULATIONS=OFF -DBUILD_TESTING=ON
	@cmake --build "$(WORKSPACE)/build/tests" --parallel
	@ctest --test-dir "$(WORKSPACE)/build/tests" --output-on-failure
	@"$(PYTHON)" "$(WORKSPACE)/tests/integration/smoke_test.py"
	@"$(PYTHON)" "$(WORKSPACE)/tests/integration/test_menagerie.py"

test-course:
	@bash "$(WORKSPACE)/tools/scripts/test_course.sh"

doctor:
	@bash "$(WORKSPACE)/tools/scripts/doctor.sh"

help:
	@printf '%s\n' "Selected: $(KIND)/$(NAME) | Mode: $(MODE) | Output: $(OUTPUT)" \
	  'make build / run      Compile / run simulation' \
	  'make studio / view    Open selected MJCF in MuJoCo Studio' \
	  'make check            Check XML structure' \
	  'make record           Run and save numeric CSV' \
	  'make analyze/validate Validate recorded CSV' \
	  'make plot             Open recorded CSV in PlotJuggler' \
	  'make results          List saved results' \
	  'make list             List lessons and projects' \
	  'make clean            Remove selected build only' \
	  'make test             Run C++ unit tests and workspace smoke tests (no MuJoCo needed)' \
	  'make test-course      Build, record and validate all numbered lessons (SDK needed)' \
	  'make doctor           Check dependency availability' \
	  'make new PROJECT=my_robot TEMPLATE=03_joint_control  Create project' \
	  'make new LESSON=my_lesson TEMPLATE=01_free_fall      Create lesson' \
	  'make menagerie-setup   Clone shared upstream models once' \
	  'make menagerie-list    List gallery model IDs' \
	  'make menagerie-projects Create missing gallery projects' \
	  'make menagerie-scenes / model-path / inspect  Inspect selected model' \
	  'make new PROJECT=my_robot MODEL_ID=unitree_go2 TEMPLATE=03_joint_control' \
	  'Overrides: LESSON=... or PROJECT=... MODE=... OUTPUT=... MODEL=... PROFILE=...'

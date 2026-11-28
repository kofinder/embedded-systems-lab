# Shared Makefile; each lesson includes ../Makefile.
WORKSPACE := $(realpath $(dir $(lastword $(MAKEFILE_LIST))))
ifeq ($(realpath $(CURDIR)),$(WORKSPACE))
LESSON ?= joint_control
else
LESSON ?= $(notdir $(realpath $(CURDIR)))
endif

LESSON_DIR := $(WORKSPACE)/$(LESSON)
RESULTS_DIR := $(LESSON_DIR)/results
PYTHON ?= python3
MODE ?=
PROFILE ?= generic
OUTPUT ?= $(if $(MODE),$(MODE),simulation).csv
TEMPLATE ?= pendulum
MODEL ?= models/robot.xml
# Lesson defaults apply at the root and inside a lesson.
-include $(LESSON_DIR)/lesson.mk
CSV_FILE := $(RESULTS_DIR)/$(OUTPUT)
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := build

.PHONY: build run record analyze plot studio view check results list new clean help
build run studio plot check clean:
	@bash "$(WORKSPACE)/lesson.sh" "$@" "$(LESSON)" "$(MODEL)" "$(MODE)" "$(CSV_FILE)"

view: studio

record:
	@mkdir -p "$(RESULTS_DIR)"
	@tmp=$$(mktemp "$(CSV_FILE).XXXXXX"); trap 'rm -f "$$tmp"' EXIT; \
	  bash "$(WORKSPACE)/lesson.sh" run "$(LESSON)" "$(MODEL)" "$(MODE)" "$(CSV_FILE)" | \
	  "$(PYTHON)" "$(WORKSPACE)/scripts/record_csv.py" > "$$tmp"; \
	  mv -- "$$tmp" "$(CSV_FILE)"; echo "Results saved: $(CSV_FILE)"

analyze:
	@"$(PYTHON)" "$(WORKSPACE)/analysis/validate.py" "$(CSV_FILE)" --profile "$(PROFILE)" --mode "$(MODE)"

results:
	@ls -lh "$(RESULTS_DIR)"

list:
	@for f in "$(WORKSPACE)"/*/lesson.mk; do [[ -f "$$f" ]] && basename "$$(dirname "$$f")"; done

new:
	@"$(PYTHON)" "$(WORKSPACE)/scripts/new_lesson.py" "$(WORKSPACE)" "$(LESSON)" "$(TEMPLATE)"

help:
	@printf '%s\n' "Lesson: $(LESSON) | Mode: $(MODE) | Output: $(OUTPUT)" \
	  'make build / run    Compile / run C++ simulation' \
	  'make studio / view  Open selected MJCF in MuJoCo Studio' \
	  'make check          Check XML structure' \
	  'make record         Run and save numeric CSV' \
	  'make analyze        Validate recorded CSV' \
	  'make plot           Open recorded CSV in PlotJuggler' \
	  'make results        List saved results' \
	  'make list           List lessons' \
	  'make clean          Remove selected lesson build only' \
	  'make new LESSON=my_robot TEMPLATE=pendulum  Create lesson (from root)' \
	  'Overrides: LESSON=... MODE=... OUTPUT=... MODEL=... PYTHON=...'

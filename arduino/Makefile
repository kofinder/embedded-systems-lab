# Root dispatcher: choose a lesson, then invoke that lesson's Makefile.
PIO ?= pio
LESSON ?= lesson01
PORT ?=

LESSON_DIRS := $(sort $(wildcard lesson[0-9][0-9]))
LESSON_TARGETS := $(notdir $(LESSON_DIRS))

.PHONY: all build clean test run upload monitor devices help lessons $(LESSON_TARGETS) check-lesson

all: build

check-lesson:
	@test -f "$(LESSON)/Makefile" || { echo "Unknown lesson '$(LESSON)'. Run 'make lessons' to list lessons."; exit 2; }

build: check-lesson
	$(MAKE) -C $(LESSON) build

clean: check-lesson
	$(MAKE) -C $(LESSON) clean

test: check-lesson
	$(MAKE) -C $(LESSON) test

run: check-lesson
	$(MAKE) -C $(LESSON) run

upload: check-lesson
	$(MAKE) -C $(LESSON) upload

monitor: check-lesson
	$(MAKE) -C $(LESSON) monitor

devices:
	$(PIO) device list

lessons:
	@echo "Available lesson folders:"
	@printf '  %s\n' $(LESSON_TARGETS)

help:
	@echo "Arduino Uno lesson project commands:"
	@echo "  make build [LESSON=lesson01]    Compile the selected lesson (default: lesson01)"
	@echo "  make clean [LESSON=lesson01]    Remove selected lesson build files"
	@echo "  make test [LESSON=lesson01]     Run PlatformIO tests, if present"
	@echo "  make run [LESSON=lesson01]      Upload, then open the serial monitor"
	@echo "  make upload [LESSON=lesson01]   Upload selected lesson to the Uno"
	@echo "  make monitor [LESSON=lesson01]  Open selected lesson's serial monitor"
	@echo "  make devices                    List detected serial devices"
	@echo "  make lessons                    List available lessons"
	@echo "  make lesson01                   Shortcut to build lesson01"

$(LESSON_TARGETS):
	$(MAKE) --no-print-directory build LESSON=$@

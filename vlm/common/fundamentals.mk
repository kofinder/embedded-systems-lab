.DEFAULT_GOAL := help
.PHONY: help build run test clean run-python run-cpp setup
MODE ?= all
PYTHON ?= python3
help:
	@echo 'make run [MODE=python|cpp|all] | make test | make build | make clean'
setup:
	@echo 'Requires Python 3, CMake and a C++17 compiler; no pip dependencies.'
build:
	cmake -S . -B build
	cmake --build build
run-python:
	$(PYTHON) src/inference.py
run-cpp: build
	./build/lab_demo
run:
	@case "$(MODE)" in python) $(MAKE) run-python;; cpp) $(MAKE) run-cpp;; all) $(MAKE) run-python run-cpp;; *) exit 2;; esac
test: build
	$(PYTHON) ../common/test_fundamentals.py
clean:
	rm -rf build

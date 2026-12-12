PIO ?= pio
ENV ?= uno
PORT ?=

MONITOR_ARGS =
ifneq ($(PORT),)
MONITOR_ARGS += --port $(PORT)
endif

.PHONY: all build clean test run upload monitor devices help

all: build

build:
	$(PIO) run -e $(ENV)

clean:
	$(PIO) run -e $(ENV) -t clean

test:
	@if find test -type f -name 'test_*.cpp' -print -quit 2>/dev/null | grep -q .; then \
		$(PIO) test -e $(ENV); \
	else \
		echo "No PlatformIO tests yet in this lesson. Add test/test_*/test_*.cpp to enable make test."; \
	fi

run: upload
	$(MAKE) monitor

upload:
	$(PIO) run -e $(ENV) -t upload

monitor:
	$(PIO) device monitor -e $(ENV) $(MONITOR_ARGS)

devices:
	$(PIO) device list

help:
	@echo "Lesson commands: make build, clean, test, run, upload, monitor, devices"
	@echo "run uploads this lesson, then opens its serial monitor."

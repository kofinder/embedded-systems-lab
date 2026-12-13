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
	@echo "No test sources are configured for this lesson yet."
run: upload
	$(MAKE) monitor
upload:
	$(PIO) run -e $(ENV) -t upload
monitor:
	$(PIO) device monitor -e $(ENV) $(MONITOR_ARGS)
devices:
	$(PIO) device list
help:
	@echo "make build clean test run upload monitor devices"

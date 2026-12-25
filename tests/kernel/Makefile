# Builds and runs the test with the real FreeRTOS kernel, only on Linux:
#   make KERNEL=<directory of FreeRTOS-Kernel>

KERNEL ?= kernel
PORT := $(KERNEL)/portable/ThirdParty/GCC/Posix
GENERATED := ../data/example
BUILD := build

CPPFLAGS := -D_GNU_SOURCE -I. -I$(GENERATED) \
	-isystem $(KERNEL)/include -isystem $(PORT) -isystem $(PORT)/utils
CFLAGS := -g -O1
WARNINGS := -std=c99 -Wall -Wextra -Wpedantic -Wconversion -Wshadow \
	-Wstrict-prototypes -Wmissing-prototypes -Werror
CXXFLAGS := -g -O1 -std=c++11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror

OURS := $(BUILD)/app_motor_task.o $(BUILD)/app_log_task.o $(BUILD)/main.o
CPP := $(BUILD)/cpp_component.o
FREERTOS := $(addprefix $(BUILD)/,tasks.o queue.o list.o port.o wait_for_event.o)

VPATH := $(GENERATED):$(KERNEL):$(PORT):$(PORT)/utils

.PHONY: run
run: $(BUILD)/test
	timeout 60 $(BUILD)/test

# No heap_*.c of FreeRTOS: a dynamic allocation would not link
$(BUILD)/test: $(OURS) $(CPP) $(FREERTOS)
	$(CXX) $^ -o $@ -pthread

$(OURS): CFLAGS += $(WARNINGS)
$(FREERTOS): CFLAGS += -w

$(BUILD)/%.o: %.c | $(BUILD)
	$(CC) $(CPPFLAGS) $(CFLAGS) -c $< -o $@

$(BUILD)/%.o: %.cpp | $(BUILD)
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) -c $< -o $@

$(BUILD):
	mkdir -p $@

CXX ?= g++
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -fPIC -Icore/cpp/include
LDFLAGS ?= -shared

SRC := core/cpp/src/system_detector.cpp core/cpp/src/executable_info.cpp core/cpp/src/process_monitor.cpp
OBJ := $(SRC:.cpp=.o)
LIB := build/libexeloader_core.so

all: $(LIB)

build:
	mkdir -p build

$(LIB): build $(OBJ)
	$(CXX) $(LDFLAGS) -o $@ $(OBJ)

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -f $(OBJ) $(LIB)
	rm -rf build

.PHONY: all clean build
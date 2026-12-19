CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -Wno-missing-field-initializers

all: pyrocell test

pyrocell: main.cpp pyrocell.cpp pyrocell.hpp
	$(CXX) $(CXXFLAGS) -o $@ main.cpp pyrocell.cpp

test: test.cpp pyrocell.cpp pyrocell.hpp
	$(CXX) $(CXXFLAGS) -UNDEBUG -o $@ test.cpp pyrocell.cpp
	./test

clean:
	rm -f pyrocell test

.PHONY: all clean

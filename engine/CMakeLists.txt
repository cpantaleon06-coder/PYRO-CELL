cmake_minimum_required(VERSION 3.20)
project(pyrocell_engine LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release)
endif()

add_library(pyrocell_engine STATIC src/balances.cpp)
target_include_directories(pyrocell_engine PUBLIC include)
if(MSVC)
  target_compile_options(pyrocell_engine PRIVATE /W4 /WX /fp:precise)
else()
  # No -ffast-math and no FMA contraction: results must match the Python reference.
  target_compile_options(pyrocell_engine PRIVATE -Wall -Wextra -Werror -ffp-contract=off)
endif()

enable_testing()
add_executable(test_balances tests/test_balances.cpp)
target_link_libraries(test_balances PRIVATE pyrocell_engine)
add_test(NAME balances COMMAND test_balances)

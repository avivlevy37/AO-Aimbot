cmake_minimum_required(VERSION 3.24)
project(screenshot_tools LANGUAGES CXX)

find_package(Boost COMPONENTS safe_numerics CONFIG REQUIRED)
find_package(Python3 COMPONENTS Interpreter Development CONFIG REQUIRED)
find_package(cppwinrt CONFIG REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

find_package(OpenCV CONFIG REQUIRED)
include_directories(${OpenCV_INCLUDE_DIRECTORIES})

add_compile_definitions(
        WIN32_LEAN_AND_MEAN
        NOMINMAX
        STRICT
)

add_compile_options(
        $<$<CXX_COMPILER_ID:MSVC>:/permissive->
        $<$<CXX_COMPILER_ID:MSVC>:/MP>
        $<$<CONFIG:Release>:/O2>
)

add_link_options(
        $<$<CONFIG:Release>:/OPT:REF>
        $<$<CONFIG:Release>:/OPT:ICF>
)

add_subdirectory(src/cpp)

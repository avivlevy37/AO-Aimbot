add_library(_pybind_capture
        PybindCapture.cpp
)
target_sources(_pybind_capture PUBLIC
        FILE_SET HEADERS
        FILES PybindCapture.h
)
target_compile_features(_pybind_capture PUBLIC
        cxx_std_20
)
target_link_libraries(_pybind_capture
        PUBLIC
        Python3::Module
        pybind11::module
        ScreenshotTools::Capture::WinRTCapture
        PRIVATE
        Boost::safe_numerics
        ScreenshotTools::Handles::Monitor
        ScreenshotTools::Utils::BGRA
)
add_library(ScreenshotTools::Bindings::PybindCapture ALIAS _pybind_capture)


pybind11_add_module(_core
        core_module.cpp
)
target_link_libraries(_core PRIVATE
        Python3::Module
        ScreenshotTools::Bindings::PybindCapture
        ScreenshotTools::Utils::WinRTInitializer
        pybind11::module
)
install(TARGETS _core
        LIBRARY DESTINATION screenshot_tools
        RUNTIME DESTINATION screenshot_tools
)


pybind11_add_module(_handles
        handle_module.cpp
)
target_link_libraries(_handles PRIVATE
        Python3::Module
        ScreenshotTools::Handles::Monitor
        ScreenshotTools::Handles::Window
        ScreenshotTools::Utils::WinRTInitializer
        pybind11::module
)
install(TARGETS _handles
        DESTINATION screenshot_tools
        RUNTIME DESTINATION screenshot_tools
)

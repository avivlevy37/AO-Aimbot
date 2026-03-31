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

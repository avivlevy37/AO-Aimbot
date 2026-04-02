option(SCREENSHOT_TOOLS_BUILD_PYTHON "Build Python bindings" ON)
option(SCREENSHOT_TOOLS_BUILD_MAIN "Build main.cpp" ON)

add_subdirectory(Handles)
add_subdirectory(Utils)

# Depends on Handles/ + Utils/
add_subdirectory(Capture)

if(SCREENSHOT_TOOLS_BUILD_PYTHON)
    # Depends on Capture/ + Handles/ + Utils/
    add_subdirectory(Bindings)
endif()

if (SCREENSHOT_TOOLS_BUILD_MAIN)
    # Depends on Capture/ + Handles/ + Utils/
    add_executable(main
            main.cpp
    )
    target_link_libraries(main PRIVATE
            Boost::safe_numerics
            ScreenshotTools::Capture::WinRTCapture
            ScreenshotTools::Handles::Monitor
            ScreenshotTools::Handles::Window
            ScreenshotTools::Utils::BGRA
            ScreenshotTools::Utils::WinRTInitializer
            ${OpenCV_LIBS}
    )
endif()

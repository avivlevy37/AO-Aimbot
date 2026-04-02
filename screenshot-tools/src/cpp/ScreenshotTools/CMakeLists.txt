add_subdirectory(Handles)
add_subdirectory(Utils)

# Depends on Handles/ + Utils/
add_subdirectory(Capture)


# Depends on Capture/ + Handles/ + Utils/
add_subdirectory(Bindings)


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

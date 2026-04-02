add_library(_handle_interface INTERFACE)
target_sources(_handle_interface INTERFACE
        FILE_SET HEADERS
        FILES IHandle.h
)
target_compile_features(_handle_interface INTERFACE cxx_std_23)
target_link_libraries(_handle_interface INTERFACE
        Microsoft::CppWinRT
)
add_library(ScreenshotTools::Handles::IHandle ALIAS _handle_interface)


# Depends on ScreenshotTools::Handles::IHandle
add_library(_monitor
        MonitorHandle.cpp
)
target_sources(_monitor PUBLIC
        FILE_SET HEADERS
        FILES MonitorHandle.h
)
target_link_libraries(_monitor PUBLIC
        ScreenshotTools::Handles::IHandle
        windowsapp
)
add_library(ScreenshotTools::Handles::Monitor ALIAS _monitor)


# Depends on ScreenshotTools::Handles::IHandle
add_library(_window
        WindowHandle.cpp
)
target_sources(_window PUBLIC
        FILE_SET HEADERS
        FILES WindowHandle.h
)
target_link_libraries(_window PUBLIC
        ScreenshotTools::Handles::IHandle
        windowsapp
)
add_library(ScreenshotTools::Handles::Window ALIAS _window)

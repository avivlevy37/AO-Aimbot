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

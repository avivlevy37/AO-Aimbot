add_library(_winrt_frame_pool
        WinRTFramePool.cpp
)
target_sources(_winrt_frame_pool PUBLIC
        FILE_SET HEADERS
        FILES WinRTFramePool.h
)
target_compile_features(_winrt_frame_pool PUBLIC cxx_std_23)
target_link_libraries(_winrt_frame_pool
        PUBLIC
        Microsoft::CppWinRT
        ScreenshotTools::Handles::IHandle
        d3d11
        dxgi
        PRIVATE
        windowsapp
)
add_library(ScreenshotTools::Capture::WinRTFramePool ALIAS _winrt_frame_pool)


# Depends on ScreenshotTools::Capture::WinRTFramePool
add_library(_winrt_capture
        WinRTCapture.cpp
)
target_sources(_winrt_capture INTERFACE
        FILE_SET HEADERS
        FILES WinRTCapture.h
)
target_link_libraries(_winrt_capture
        PUBLIC
        d3d11
        ScreenshotTools::Capture::WinRTFramePool
        ScreenshotTools::Utils::StagingTextures
        PRIVATE
        ScreenshotTools::Utils::Mapper
)
add_library(ScreenshotTools::Capture::WinRTCapture ALIAS _winrt_capture)

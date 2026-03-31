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

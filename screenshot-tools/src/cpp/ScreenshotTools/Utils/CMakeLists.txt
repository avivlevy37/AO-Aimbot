add_library(_bgra INTERFACE)
target_sources(_bgra INTERFACE
        FILE_SET HEADERS
        FILES BGRA.h
)
add_library(ScreenshotTools::Utils::BGRA ALIAS _bgra)


add_library(_mapper INTERFACE)
target_sources(_mapper INTERFACE
        FILE_SET HEADERS
        FILES Mapper.h
)
target_link_libraries(_mapper INTERFACE
        d3d11
        Microsoft::CppWinRT
)
add_library(ScreenshotTools::Utils::Mapper ALIAS _mapper)


add_library(_staging_textures INTERFACE)
target_sources(_staging_textures INTERFACE
        FILE_SET HEADERS
        FILES StagingTextures.hpp
)
target_link_libraries(_staging_textures INTERFACE
        d3d11
)
add_library(ScreenshotTools::Utils::StagingTextures ALIAS _staging_textures)


add_library(_winrt_initializer
        WinRTInitializer.cpp
)
target_sources(_winrt_initializer PUBLIC
        FILE_SET HEADERS
        FILES WinRTInitializer.h
)
target_compile_features(_winrt_initializer PUBLIC
        cxx_std_23
)
target_link_libraries(_winrt_initializer PUBLIC
        Microsoft::CppWinRT
)
add_library(ScreenshotTools::Utils::WinRTInitializer ALIAS _winrt_initializer)

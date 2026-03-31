#ifndef REDO_SCREENSHOTS_WINRT_INITIALIZER_H
#define REDO_SCREENSHOTS_WINRT_INITIALIZER_H

#include <cstdint>
#include <limits>

#include <winrt/base.h>

namespace ScreenshotTools::Utils {
    class WinRTInitializer {
    public:
        explicit WinRTInitializer(const winrt::apartment_type type = winrt::apartment_type::multi_threaded);

        ~WinRTInitializer();

    private:
        static std::size_t m_refCount;
        using count_limits_t = std::numeric_limits<decltype(m_refCount)>;
    };
} // ScreenshotTools::Utils

#endif //REDO_SCREENSHOTS_WINRT_INITIALIZER_H

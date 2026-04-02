#ifndef SCREENSHOT_TOOLS_BGRA_H
#define SCREENSHOT_TOOLS_BGRA_H

#include <cstdint>
#include <type_traits>

namespace ScreenshotTools::Utils {
    struct BGRA {
        using channel_t = std::uint8_t;

        enum EChannel : std::uint8_t {
            CHANNEL_BLUE,
            CHANNEL_GREEN,
            CHANNEL_RED,
            CHANNEL_ALPHA,
            CHANNEL_COUNT
        };

        channel_t blue;
        channel_t green;
        channel_t red;
        channel_t alpha;
    };

    static_assert(std::is_standard_layout_v<BGRA>);
    static_assert(std::is_trivially_copy_assignable_v<BGRA>);
    static_assert(sizeof(BGRA) == 4);

} // ScreenshotTools::Utils

#endif //SCREENSHOT_TOOLS_BGRA_H

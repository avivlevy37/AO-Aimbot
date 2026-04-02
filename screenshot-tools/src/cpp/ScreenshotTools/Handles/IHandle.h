#ifndef SCREENSHOT_TOOLS_HANDLE_INTERFACE_H
#define SCREENSHOT_TOOLS_HANDLE_INTERFACE_H

#include <winrt/windows.graphics.capture.h>

namespace ScreenshotTools::Handles {
    class IHandle {
    public:
        using item_t = winrt::Windows::Graphics::Capture::GraphicsCaptureItem;

        virtual ~IHandle() = default;

        /**
         * Get a WGC-compatible capture item from the handle.
         */
        explicit virtual operator item_t() const = 0;

    protected:
        static constexpr auto guid = winrt::guid_of<item_t>();
    };
} // ScreenshotTools::Handles

#endif //SCREENSHOT_TOOLS_HANDLE_INTERFACE_H

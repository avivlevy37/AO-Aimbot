#ifndef SCREENSHOT_TOOLS_WINDOW_H
#define SCREENSHOT_TOOLS_WINDOW_H

#include "IHandle.h"

#include <string>

#include <Windows.h>

namespace ScreenshotTools::Handles {
    class WindowHandle;

    class WindowHandle : public IHandle {
    public:
        /**
         * Construct an HWND-holding handler.
         *
         * @param windowName The name of the program of the window to find.
         * @throws std::runtime_error If no window was found.
         */
        explicit WindowHandle(const std::string &windowName);

        ~WindowHandle() override = default;

        explicit operator winrt::Windows::Graphics::Capture::GraphicsCaptureItem() const override;

    private:
        const HWND m_window;
    };
} // ScreenshotTools::Handles

#endif //SCREENSHOT_TOOLS_WINDOW_H

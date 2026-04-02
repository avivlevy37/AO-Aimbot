#ifndef SCREENSHOT_TOOLS_MONITOR_H
#define SCREENSHOT_TOOLS_MONITOR_H

#include "IHandle.h"

#include <Windows.h>

namespace ScreenshotTools::Handles {
    class MonitorHandle;

    class MonitorHandle : public IHandle {
    public:
        MonitorHandle() noexcept;

        /**
         * Construct an HMONITOR-holding object from a point on the screen.
         * @param point
         * @throws std::runtime_error If no monitor was found.
         */
        explicit MonitorHandle(POINT point);

        /**
         * Construct an HMONITOR-holding object from a rectangle on the screen.
         * @param rect
         * @throws std::runtime_error If no monitor was found.
         */
        explicit MonitorHandle(const RECT &rect);

        ~MonitorHandle() override = default;

        explicit operator item_t() const override;

    private:
        const HMONITOR m_monitor;
    };
} // ScreenshotTools::Handles

#endif //SCREENSHOT_TOOLS_MONITOR_H

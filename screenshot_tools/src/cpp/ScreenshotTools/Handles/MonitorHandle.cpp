#include "MonitorHandle.h"

#include <sstream>
#include <stdexcept>

#include <Windows.Graphics.Capture.Interop.h>

namespace ScreenshotTools::Handles {
    MonitorHandle::MonitorHandle() noexcept
        : m_monitor{MonitorFromWindow(GetDesktopWindow(), MONITOR_DEFAULTTOPRIMARY)} {
    }

    MonitorHandle::operator winrt::Windows::Graphics::Capture::GraphicsCaptureItem() const {
        const auto factory = winrt::get_activation_factory<
            winrt::Windows::Graphics::Capture::GraphicsCaptureItem,
            IGraphicsCaptureItemInterop>();

        winrt::Windows::Graphics::Capture::GraphicsCaptureItem item{nullptr};
        winrt::check_hresult(
            factory->CreateForMonitor(
                m_monitor,
                guid,
                winrt::put_abi(item)));
        return item;
    }

    MonitorHandle::MonitorHandle(const POINT point)
        : m_monitor{MonitorFromPoint(point, MONITOR_DEFAULTTONULL)} {
        if (!m_monitor) {
            std::stringstream message;
            message << "Point (" << point.x << ", " << point.y << ") did not resolve to any monitor!";

            throw std::runtime_error{message.str()};
        }
    }

    MonitorHandle::MonitorHandle(const RECT &rect)
        : m_monitor{MonitorFromRect(&rect, MONITOR_DEFAULTTONEAREST)} {
        if (!m_monitor) {
            std::stringstream message;
            message << "Rectangle "
                    << "(" << rect.left << ", " << rect.top << ")-"
                    << "(" << rect.right << ", " << rect.bottom << ") "
                    << "did not resolve to any monitor!";

            throw std::runtime_error{message.str()};
        }
    }
} // ScreenshotTools::Handles

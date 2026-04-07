#include "WindowHandle.h"

#include <sstream>
#include <stdexcept>

#include <Windows.Graphics.Capture.Interop.h>

namespace ScreenshotTools::Handles {
    WindowHandle::WindowHandle(const std::string &windowName)
        : m_window{FindWindowA(nullptr, windowName.c_str())} {
        if (!m_window) {
            std::stringstream message;
            message << "Cannot find window: " << windowName;

            throw std::runtime_error(message.str());
        }
    }

    WindowHandle::operator winrt::Windows::Graphics::Capture::GraphicsCaptureItem() const {
        const auto factory = winrt::get_activation_factory<
            winrt::Windows::Graphics::Capture::GraphicsCaptureItem,
            IGraphicsCaptureItemInterop>();

        winrt::Windows::Graphics::Capture::GraphicsCaptureItem item{nullptr};
        winrt::check_hresult(
            factory->CreateForWindow(
                m_window,
                guid,
                winrt::put_abi(item)));
        return item;
    }
} // ScreenshotTools::Handles

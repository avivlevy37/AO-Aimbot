#include "WinRTInitializer.h"

namespace ScreenshotTools::Utils {
    std::size_t WinRTInitializer::m_refCount{};

    WinRTInitializer::WinRTInitializer(const winrt::apartment_type type) {
        if (!m_refCount)
            winrt::init_apartment(type);
        if (m_refCount < count_limits_t::max())
            ++m_refCount;
    }

    WinRTInitializer::~WinRTInitializer() {
        if (m_refCount > count_limits_t::min())
            --m_refCount;
        if (!m_refCount)
            winrt::uninit_apartment();
    }
} // ScreenshotTools::Utils

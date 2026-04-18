#ifndef SCREENSHOTS_WINRT_CAPTURE_H
#define SCREENSHOTS_WINRT_CAPTURE_H

#include "StagingTextures.hpp"
#include "WinRTFramePool.h"

#include <atomic>
#include <condition_variable>
#include <mutex>
#include <optional>
#include <thread>

#include <d3d11.h>
#include <winrt/windows.foundation.h>
#include <winrt/windows.graphics.capture.h>

namespace ScreenshotTools::Capture {
    class WinRTCapture : public WinRTFramePool {
    public:
        explicit WinRTCapture(const PoolArgs &args);

        ~WinRTCapture() override;

        void StartSession();

        void CloseSession() noexcept {
            std::unique_lock handlerLock{m_handlerMtx};
            CloseSession(handlerLock);
            handlerLock.unlock();
        }

        bool IsSessionActive() const { return static_cast<bool>(m_session); }

    protected:
        virtual void OnFrame(const winrt::Windows::Graphics::SizeInt32 &size,
                             const D3D11_MAPPED_SUBRESOURCE &mapped) = 0;

        virtual void OnFrame(std::nullopt_t) {
        }

    private:
        void CloseSession(const std::unique_lock<std::mutex> &handlerLock) noexcept;

        void HandleFrame(const winrt::Windows::Graphics::Capture::Direct3D11CaptureFramePool &framePool,
                         const winrt::Windows::Foundation::IInspectable &inspectable);

        void ResizeLoop();

        winrt::Windows::Graphics::Capture::GraphicsCaptureSession m_session;
        revoker_t m_revoker;
        Utils::StagingTextures<> m_textures;

        std::atomic<bool> m_isHandlerRunning;
        std::atomic<bool> m_isShutDown;
        std::optional<winrt::Windows::Graphics::SizeInt32> m_resizeTo;

        std::thread m_resizeThread;

        std::mutex m_handlerMtx;
        std::condition_variable m_resizeCv;
    };
} // ScreenshotTools::Capture

#endif //SCREENSHOTS_WINRT_CAPTURE_H

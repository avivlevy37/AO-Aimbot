#ifndef SCREENSHOTS_WINRT_FRAME_POOL_H
#define SCREENSHOTS_WINRT_FRAME_POOL_H

#include "IHandle.h"

#include <initializer_list>

#include <d3d11.h>
#include <winrt/windows.graphics.capture.h>
#include <winrt/windows.graphics.directx.direct3d11.h>

namespace ScreenshotTools::Capture {
    class WinRTFramePool {
    public:
        struct PoolArgs {
            const Handles::IHandle &handle;
            const std::initializer_list<D3D_FEATURE_LEVEL> &featureLevels;
            std::int32_t bufferCount;
            winrt::Windows::Graphics::DirectX::DirectXPixelFormat pixelFormat;
        };

        explicit WinRTFramePool(const PoolArgs &args);

        virtual ~WinRTFramePool();

    protected:
        using handler_t = winrt::Windows::Foundation::TypedEventHandler<
            winrt::Windows::Graphics::Capture::Direct3D11CaptureFramePool,
            winrt::Windows::Foundation::IInspectable>;

        using revoker_t = winrt::event_revoker<winrt::Windows::Graphics::Capture::IDirect3D11CaptureFramePool>;

        void RecreateFramePool(const winrt::Windows::Graphics::SizeInt32 &frameSize);

        [[nodiscard]] auto CreateCaptureSession() const {
            return m_framePool.CreateCaptureSession(m_captureItem);
        }

        [[nodiscard]] revoker_t FrameArrived(const handler_t &handler) const {
            return m_framePool.FrameArrived(winrt::auto_revoke, handler);
        }

        [[nodiscard]] auto TryGetNextFrame() const { return m_framePool.TryGetNextFrame(); }

        [[nodiscard]] const winrt::Windows::Graphics::SizeInt32 &GetCurrentSize() const { return m_frameSize; }
        [[nodiscard]] const winrt::com_ptr<ID3D11Device> &GetD3D11Device() const { return m_d3d11Device; }
        [[nodiscard]] const winrt::com_ptr<ID3D11DeviceContext> &GetD3D11Context() const { return m_d3d11Context; }

        const std::int32_t m_bufferCount;
        const winrt::Windows::Graphics::DirectX::DirectXPixelFormat m_pixelFormat;

    private:
        winrt::com_ptr<ID3D11Device> m_d3d11Device;
        winrt::com_ptr<ID3D11DeviceContext> m_d3d11Context;

        winrt::Windows::Graphics::DirectX::Direct3D11::IDirect3DDevice m_directD3d11Device;

        winrt::Windows::Graphics::Capture::GraphicsCaptureItem m_captureItem;
        winrt::Windows::Graphics::Capture::Direct3D11CaptureFramePool m_framePool;

        winrt::Windows::Graphics::SizeInt32 m_frameSize;
    };
} // ScreenshotTools::Capture

#endif //SCREENSHOTS_WINRT_FRAME_POOL_H

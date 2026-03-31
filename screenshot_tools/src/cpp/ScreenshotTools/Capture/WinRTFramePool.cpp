#include "WinRTFramePool.h"

#include <stdexcept>

#include <windows.h>
#include <inspectable.h>

#include <Windows.Graphics.Capture.Interop.h>
#include <windows.graphics.directx.direct3d11.interop.h>
#include <winrt/windows.foundation.h>

namespace ScreenshotTools::Capture {
    WinRTFramePool::WinRTFramePool(const PoolArgs &args)
        : m_bufferCount{args.bufferCount},
          m_pixelFormat{args.pixelFormat},
          m_captureItem{static_cast<winrt::Windows::Graphics::Capture::GraphicsCaptureItem>(args.handle)},
          m_framePool{nullptr} {
        if (m_bufferCount <= 0)
            throw std::invalid_argument{"Buffer count must be positive, got: " + std::to_string(m_bufferCount)};

        winrt::check_hresult(
            D3D11CreateDevice(
                nullptr,
                D3D_DRIVER_TYPE_HARDWARE,
                nullptr,
                D3D11_CREATE_DEVICE_BGRA_SUPPORT,
                args.featureLevels.size() ? args.featureLevels.begin() : nullptr,
                args.featureLevels.size(),
                D3D11_SDK_VERSION,
                m_d3d11Device.put(),
                nullptr,
                m_d3d11Context.put()));

        const auto dxgiDevice = m_d3d11Device.as<IDXGIDevice>();
        winrt::com_ptr<IInspectable> inspectable;

        winrt::check_hresult(
            CreateDirect3D11DeviceFromDXGIDevice(
                dxgiDevice.get(),
                inspectable.put()));
        m_directD3d11Device = inspectable.as<winrt::Windows::Graphics::DirectX::Direct3D11::IDirect3DDevice>();

        m_frameSize = m_captureItem.Size();
        m_framePool = winrt::Windows::Graphics::Capture::Direct3D11CaptureFramePool::CreateFreeThreaded(
            m_directD3d11Device,
            m_pixelFormat,
            m_bufferCount,
            m_frameSize);
    }

    WinRTFramePool::~WinRTFramePool() {
        if (m_framePool)
            m_framePool.Close();
    }

    void WinRTFramePool::RecreateFramePool(const winrt::Windows::Graphics::SizeInt32 &frameSize) {
        m_frameSize = frameSize;
        m_framePool.Recreate(
            m_directD3d11Device,
            m_pixelFormat,
            m_bufferCount,
            m_frameSize);
    }
} // ScreenshotTools::Capture

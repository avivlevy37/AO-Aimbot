#include "WinRTCapture.h"

#include "Mapper.h"

#include <memory>

#include <windows.graphics.directx.direct3d11.interop.h>

namespace ScreenshotTools::Capture {
    WinRTCapture::WinRTCapture(const PoolArgs &args)
        : WinRTFramePool{args},
          m_session{nullptr},
          m_textures{GetD3D11Device()},
          m_isHandlerRunning{false},
          m_isShutDown{false},
          m_resizeThread{&WinRTCapture::ResizeLoop, this} {
        m_textures.CreateTextures(GetCurrentSize());
    }

    WinRTCapture::~WinRTCapture() {
        CloseSession();
        m_isShutDown = true;
        m_resizeCv.notify_all();
        m_resizeThread.join();
    }

    void WinRTCapture::StartSession() {
        if (m_session)
            throw std::exception{"Tried to start session, but there's already one active!"};
        m_session = CreateCaptureSession();
        m_session.IsCursorCaptureEnabled(true);

        const handler_t handler = [this](const auto &framePool, const auto &inspectable) {
            return HandleFrame(framePool, inspectable);
        };
        m_revoker = FrameArrived(handler);
        m_session.StartCapture();
    }

    void WinRTCapture::CloseSession(const std::unique_lock<std::mutex> &handlerLock) noexcept {
        using lock_t = std::lock_guard<std::mutex>;

        const auto myLock = !handlerLock.owns_lock() ?
            std::make_unique<lock_t>(m_handlerMtx) :
            std::unique_ptr<lock_t>{nullptr};

        if (!m_session)
            return;
        if (m_revoker)
            m_revoker.revoke();
        m_session.Close();
        m_session = nullptr;
    }

    void WinRTCapture::HandleFrame(const winrt::Windows::Graphics::Capture::Direct3D11CaptureFramePool &framePool,
                                   const winrt::Windows::Foundation::IInspectable &) {
        auto lock = std::make_unique<std::lock_guard<std::mutex> >(m_handlerMtx);

        if (!m_session || m_isShutDown.load())
            return;

        if (m_resizeTo.has_value()) {
            OnFrame(std::nullopt);
            return;
        }

        const auto frame = framePool.TryGetNextFrame();
        if (!frame) {
            OnFrame(std::nullopt);
            return;
        }

        const auto size = frame.ContentSize();
        if (size != GetCurrentSize()) {
            OnFrame(std::nullopt);

            m_resizeTo = size;
            lock.reset(nullptr);
            m_resizeCv.notify_all();
            return;
        }

        const auto surface = frame.Surface();
        const auto access = surface.as<
            Windows::Graphics::DirectX::Direct3D11::IDirect3DDxgiInterfaceAccess>();

        Utils::StagingTextures<>::index_t indexToLoad, _, indexToMap;
        m_textures.GetIndices(indexToLoad, _, indexToMap);

        winrt::com_ptr<ID3D11Texture2D> frameTexture;
        winrt::check_hresult(
            access->GetInterface(
                winrt::guid_of<ID3D11Texture2D>(),
                frameTexture.put_void()));

        const auto &context = GetD3D11Context();
        context->CopyResource(
            m_textures[indexToLoad].get(),
            frameTexture.get());
        frame.Close();

        if (const auto isReady = m_textures.Tick(); !isReady) {
            OnFrame(std::nullopt);
            return;
        }

        D3D11_MAPPED_SUBRESOURCE mapped;
        Utils::Mapper mapper{
            context,
            m_textures[indexToMap],
            0,
            D3D11_MAP_READ,
            0,
            mapped
        };
        OnFrame(size, mapped);
    }

    void WinRTCapture::ResizeLoop() {
        while (true) {
            std::unique_lock handlerLock{m_handlerMtx};
            m_resizeCv.wait(handlerLock, [this] {
                return m_resizeTo.has_value() || m_isShutDown.load();
            });
            if (m_isShutDown.load()) {
                handlerLock.unlock();
                return;
            }

            {
                winrt::Windows::Graphics::SizeInt32 &size = m_resizeTo.value();
                CloseSession(handlerLock);
                m_textures.CreateTextures(size);
                RecreateFramePool(size);
            }
            m_resizeTo = std::nullopt;
            handlerLock.unlock();
            StartSession();
        }
    }
} // ScreenshotTools::Capture

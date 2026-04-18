#include "PybindCapture.h"

#include "BGRA.h"
#include "MonitorHandle.h"
#include "WinRTFramePool.h"

#include <boost/safe_numerics/safe_integer.hpp>

namespace ScreenshotTools::Bindings {
    PybindCapture::PybindCapture(const Handles::IHandle &handle, const bool deepCopy)
        : WinRTCapture{
              PoolArgs{
                  .handle = handle,
                  .featureLevels = {},
                  .bufferCount = POOL_BUFFER_COUNT,
                  .pixelFormat = winrt::Windows::Graphics::DirectX::DirectXPixelFormat::B8G8R8A8UIntNormalized
              }
          },
          m_isDeepCopy{deepCopy},
          m_isEmpty{} {
    }

    PybindCapture::PybindCapture(const bool deepCopy)
        : PybindCapture{Handles::MonitorHandle{}, deepCopy} {
    }

    std::optional<PybindCapture::frame_t> PybindCapture::Next() {
        if (!IsSessionActive())
            throw std::runtime_error{"Tried to obtain frame, but there is no capture active!"};

        std::unique_lock lock{m_bufferMtx};
        m_bufferReadyCv.wait(lock);

        if (m_isEmpty)
            return std::nullopt;

        if (!m_frameBuffer.has_value())
            std::abort();

        const auto &frame = m_frameBuffer.value();

        const boost::safe_numerics::safe<std::size_t> elements = static_cast<std::size_t>(frame.shape);
        const boost::safe_numerics::safe<std::size_t> copySize = elements * sizeof(buffer_t::elem_t);

        if (m_isDeepCopy) {
            pybind11::array_t<unsigned char> result{frame.shape};
            std::memcpy(result.mutable_data(), frame.data.get(), copySize);

            return result;
        }

        if (!m_bufferForNext.has_value() || m_bufferForNext.value().shape != frame.shape)
            m_bufferForNext = buffer_t{frame.shape};

        const auto &buffer = m_bufferForNext.value();
        std::memcpy(buffer.data.get(), frame.data.get(), copySize);
        return frame_t{buffer.shape, buffer.data.get()};
    }

    PybindCapture::buffer_t::shape_t::operator std::size_t() const {
        boost::safe_numerics::safe<dim_t> sizeProduct{1};
        for (holds_edim_t i{}; i < DIM_COUNT; ++i)
            sizeProduct *= at(i);
        return sizeProduct;
    }

    PybindCapture::buffer_t::buffer_t(const shape_t &shape)
        : data{std::make_unique<data_t>(static_cast<std::size_t>(shape))},
          shape{shape} {
    }

    void PybindCapture::OnFrame(const winrt::Windows::Graphics::SizeInt32 &size,
                                const D3D11_MAPPED_SUBRESOURCE &mapped) {
        if (size.Width < 0 || size.Height < 0)
            std::abort();

        const buffer_t::shape_t expectedDimensions{
            static_cast<buffer_t::dim_t>(size.Height),
            static_cast<buffer_t::dim_t>(size.Width),
            Utils::BGRA::CHANNEL_COUNT
        };

        const boost::safe_numerics::safe<std::size_t> columnSize = sizeof(Utils::BGRA);
        const boost::safe_numerics::safe<std::size_t> rowSize = columnSize * size.Width;

        std::unique_lock lock{m_bufferMtx};
        if (!m_frameBuffer.has_value() || m_frameBuffer.value().shape != expectedDimensions)
            m_frameBuffer = buffer_t{expectedDimensions};

        const auto &buffer = m_frameBuffer.value();

        auto src = static_cast<const std::uint8_t *>(mapped.pData);
        auto dst = buffer.data.get();
        for (std::size_t y{}; y < size.Height; ++y) {
            std::memcpy(dst, src, rowSize);
            src += mapped.RowPitch;
            dst += static_cast<std::size_t>(rowSize);
        }

        m_isEmpty = false;
        lock.unlock();
        m_bufferReadyCv.notify_all();
    }

    void PybindCapture::OnFrame(std::nullopt_t) {
        std::unique_lock lock{m_bufferMtx};
        m_isEmpty = true;

        lock.unlock();
        m_bufferReadyCv.notify_all();
    }
} // ScreenshotTools::Bindings

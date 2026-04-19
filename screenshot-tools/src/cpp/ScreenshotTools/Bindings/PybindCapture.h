#ifndef SCREENSHOTS_PYBIND_CAPTURE_H
#define SCREENSHOTS_PYBIND_CAPTURE_H

#include "IHandle.h"
#include "WinRTCapture.h"

#include <pybind11/pytypes.h>
#include <pybind11/numpy.h>

#include <array>
#include <condition_variable>
#include <memory>
#include <mutex>
#include <optional>

namespace ScreenshotTools::Bindings {
    class PybindCapture final : public Capture::WinRTCapture {
    public:
        using frame_t = pybind11::array_t<std::uint8_t>;

        explicit PybindCapture(const Handles::IHandle &handle, bool deepCopy = false);

        explicit PybindCapture(bool deepCopy = false);

        ~PybindCapture() override = default;

        PybindCapture &Iter() { return *this; }

        PybindCapture &Enter() {
            StartSession();
            return *this;
        }

        /**
         * Get the latest frame, if there is one.
         *
         * @throws std::runtime_error If there's no capture session currently active.
         * @return A numpy array of std::uint8_t, or an empty one if there was no frame.
         */
        std::optional<frame_t> Next();

        void Exit(const pybind11::object & /*exception_type*/,
                  const pybind11::object & /*exception_value*/,
                  const pybind11::object & /*traceback*/) {
            CloseSession();
        }

    protected:
        void OnFrame(const winrt::Windows::Graphics::SizeInt32 &size,
                     const D3D11_MAPPED_SUBRESOURCE &mapped) override;

        void OnFrame(std::nullopt_t) override;

    private:
        struct buffer_t {
            using holds_edim_t = std::uint8_t;

            enum EDim : holds_edim_t {
                DIM_HEIGHT,
                DIM_WIDTH,
                DIM_CHANNELS,
                DIM_COUNT
            };

            using elem_t = std::uint8_t;
            using data_t = elem_t[];
            using dim_t = std::size_t;

            struct shape_t : std::array<dim_t, DIM_COUNT> {
                explicit operator std::size_t() const;
            };

            buffer_t() = delete;

            explicit buffer_t(const shape_t &);

            std::unique_ptr<data_t> data;
            shape_t shape;
        };

        static constexpr bool VERBOSE = true;
        static constexpr std::int32_t POOL_BUFFER_COUNT = 3;

        const bool m_isDeepCopy;

        std::optional<buffer_t> m_frameBuffer;
        bool m_isEmpty;

        std::mutex m_bufferMtx;
        std::condition_variable m_bufferReadyCv;
        std::optional<buffer_t> m_bufferForNext;
    };
} // ScreenshotTools::Bindings

#endif //SCREENSHOTS_PYBIND_CAPTURE_H

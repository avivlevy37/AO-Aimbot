#include "BGRA.h"
#include "MonitorHandle.h"
#include "WindowHandle.h"
#include "WinRTCapture.h"
#include "WinRTInitializer.h"

#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdlib>
#include <iostream>
#include <memory>
#include <mutex>
#include <optional>
#include <stdexcept>
#include <typeinfo>

#include <boost/safe_numerics/safe_integer.hpp>
#include <d3d11.h>
#include <opencv4/opencv2/opencv.hpp>

class MyCapture final : public ScreenshotTools::Capture::WinRTCapture {
public:
    static constexpr auto WINDOW_NAME = "Capture";

    MyCapture(cv::Mat &o_mat,
              std::mutex &mtx,
              std::condition_variable &cv,
              const PoolArgs &args)
        : WinRTCapture{args},
          mo_mat{o_mat},
          m_mtx{mtx},
          m_cv{cv} {
        cv::namedWindow(WINDOW_NAME);
    }

    ~MyCapture() override {
        cv::destroyAllWindows();
    }

protected:
    void OnFrame(std::nullopt_t) override {
        std::cerr << "Empty frame sent!" << std::endl;
    }

    void OnFrame(const winrt::Windows::Graphics::SizeInt32 &size,
                 const D3D11_MAPPED_SUBRESOURCE &mapped) override {
        if (!m_size.has_value() || m_size.value() != size) {
            m_size = size;
            mo_mat = cv::Mat{cv::Size{size.Width, size.Height}, CV_8UC4};
        }

        const boost::safe_numerics::safe<std::size_t> columnSize = sizeof(ScreenshotTools::Utils::BGRA);
        const boost::safe_numerics::safe<std::size_t> rowSize = columnSize * size.Width;

        std::unique_lock lock{m_mtx};
        auto src = static_cast<const std::uint8_t *>(mapped.pData);
        auto dst = mo_mat.data;
        for (std::size_t y{}; y < size.Height; ++y) {
            std::memcpy(dst, src, rowSize);
            src += mapped.RowPitch;
            dst += static_cast<std::size_t>(rowSize);
        }
        lock.unlock();
        m_cv.notify_all();
    }

private:
    cv::Mat &mo_mat;
    std::mutex &m_mtx;
    std::condition_variable &m_cv;

    std::optional<winrt::Windows::Graphics::SizeInt32> m_size;
};


int main(const int argc, const char **argv) {
    enum EArgs : std::uint8_t {
        ARG_PROGRAM_NAME,
        ARG_WINDOW_NAME,
        ARG_COUNT
    };

    static constexpr auto featureLevels = {
        D3D_FEATURE_LEVEL_12_2,
        D3D_FEATURE_LEVEL_12_1,
        D3D_FEATURE_LEVEL_12_0,
        D3D_FEATURE_LEVEL_11_1,
        D3D_FEATURE_LEVEL_11_0
    };
    static constexpr std::size_t bufferCount = 3;

    ScreenshotTools::Utils::WinRTInitializer _;
    if (argc != ARG_COUNT) {
        std::cerr << "Usage: " << argv[ARG_PROGRAM_NAME] << " <window_name>" << std::endl;
        return EXIT_FAILURE;
    }

    const auto windowName = argv[ARG_WINDOW_NAME];
    std::unique_ptr<ScreenshotTools::Handles::IHandle> handle;
    try {
        handle = std::make_unique<ScreenshotTools::Handles::WindowHandle>(windowName);
    } catch (const std::runtime_error &) {
        std::cerr << "Couldn't find window: " << windowName << "; falling back to primary monitor." << std::endl;
        handle = std::make_unique<ScreenshotTools::Handles::MonitorHandle>();
    }

    cv::Mat mat;
    std::mutex mtx;
    std::condition_variable cv;
    MyCapture capture{
        mat,
        mtx,
        cv,
        MyCapture::PoolArgs{
            .handle = *handle,
            .featureLevels = featureLevels,
            .bufferCount = bufferCount,
            .pixelFormat = winrt::Windows::Graphics::DirectX::DirectXPixelFormat::B8G8R8A8UIntNormalized
        }
    };
    capture.StartSession();

    std::atomic isRunning{true};
    std::atomic<std::size_t> fps{};
    std::thread fpsCounter{
        [&isRunning, &fps] {
            while (isRunning) {
                std::this_thread::sleep_for(std::chrono::seconds{1});
                std::cout << "FPS: " << fps << std::endl;
                fps = 0;
            }
        }
    };

    int key{};
    do {
        std::unique_lock lock{mtx};
        cv.wait(lock);
        cv::imshow(MyCapture::WINDOW_NAME, mat);
        lock.unlock();

        ++fps;
        key = cv::waitKey(1);
    } while (
        key != 'q' &&
        key != 27 &&
        cv::getWindowProperty(MyCapture::WINDOW_NAME, cv::WND_PROP_VISIBLE) >= 1);

    isRunning = false;
    fpsCounter.join();
}

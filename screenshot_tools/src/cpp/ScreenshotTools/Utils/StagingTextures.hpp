#ifndef STAGING_TEXTURES_H
#define STAGING_TEXTURES_H

#include <array>
#include <type_traits>

#include <d3d11.h>
#include <winrt/windows.graphics.h>

namespace ScreenshotTools::Utils {
    template<std::uint8_t N = 3>
    class StagingTextures final {
        static_assert(N >= 1);
        static_assert(N <= 8);

    public:
        using index_t = decltype(N);

        explicit StagingTextures(const winrt::com_ptr<ID3D11Device> &device)
            : m_d3d11Device{device} {
        }

        /**
         * Mark an iteration has ticked.
         *
         * @return Whether the textures are ready for the last stage of the cycle.
         */
        auto Tick() {
            m_index = GetNextIndex();
            return m_iteration++ >= N;
        }

        auto &operator[](index_t index) { return m_textures.at(index); }

        void CreateTextures(const winrt::Windows::Graphics::SizeInt32 &size) {
            m_desc.Width = size.Width;
            m_desc.Height = size.Height;
            for (auto &texture: m_textures)
                winrt::check_hresult(
                    m_d3d11Device->CreateTexture2D(
                        &m_desc,
                        nullptr,
                        texture.put()));
            m_index = 0;
            m_iteration = FIRST_ITERATION;
        }

        [[nodiscard]] auto GetIndex() const { return m_index; }

        template<typename... o_indices_t>
        void GetIndices(o_indices_t &... o_indices) const {
            static_assert(sizeof...(o_indices) == N, "Expected exactly N arguments!");
            static_assert((std::is_same_v<o_indices_t, index_t> && ...), "All N arguments must be of type index_t!");

            index_t currentIndex = m_index - 1;
            ((void) (o_indices = currentIndex = GetNextIndex(currentIndex)), ...);
        }

    private:
        [[nodiscard]] static index_t GetNextIndex(index_t index) { return ++index % N; }
        [[nodiscard]] index_t GetNextIndex() const { return GetNextIndex(m_index); }

        static constexpr std::size_t FIRST_ITERATION = 1;

        const winrt::com_ptr<ID3D11Device> &m_d3d11Device;

        std::array<winrt::com_ptr<ID3D11Texture2D>, N> m_textures;
        D3D11_TEXTURE2D_DESC m_desc{
            .Width = 0,
            .Height = 0,
            .MipLevels = 1,
            .ArraySize = 1,
            .Format = DXGI_FORMAT_B8G8R8A8_UNORM,
            .SampleDesc = DXGI_SAMPLE_DESC{
                .Count = 1,
                .Quality = 0,
            },
            .Usage = D3D11_USAGE_STAGING,
            .BindFlags = 0,
            .CPUAccessFlags = D3D11_CPU_ACCESS_READ,
            .MiscFlags = 0,
        };
        std::size_t m_iteration = FIRST_ITERATION;
        index_t m_index{};
    };
} // ScreenshotTools::Utils

#endif // STAGING_TEXTURES_H

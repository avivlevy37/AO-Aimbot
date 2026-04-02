#ifndef SCREENSHOT_TOOLS_MAPPER_H
#define SCREENSHOT_TOOLS_MAPPER_H

#include <d3d11.h>
#include <winrt/base.h>

namespace ScreenshotTools::Utils {
    class Mapper {
    public:
        Mapper(const winrt::com_ptr<ID3D11DeviceContext> &d3d11Context,
               const winrt::com_ptr<ID3D11Texture2D> &texture,
               const std::uint32_t subresource,
               const D3D11_MAP map_type,
               const UINT map_flags,
               D3D11_MAPPED_SUBRESOURCE &o_mapped)
            : m_d3d11Context{d3d11Context},
              m_texture{texture},
              m_subresource{subresource} {
            winrt::check_hresult(
                m_d3d11Context->Map(
                    m_texture.get(),
                    m_subresource,
                    map_type,
                    map_flags,
                    &o_mapped
                ));
        }

        ~Mapper() {
            m_d3d11Context->Unmap(
                m_texture.get(),
                m_subresource);
        }

    private:
        const winrt::com_ptr<ID3D11DeviceContext> &m_d3d11Context;
        const winrt::com_ptr<ID3D11Texture2D> &m_texture;
        UINT m_subresource;
    };
} // ScreenshotTools::Utils

#endif //SCREENSHOT_TOOLS_MAPPER_H

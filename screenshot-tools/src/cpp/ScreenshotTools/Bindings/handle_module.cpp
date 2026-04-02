#include <pybind11/stl.h>
#include <pybind11/pybind11.h>

#include "MonitorHandle.h"
#include "WindowHandle.h"
#include "WinRTInitializer.h"

#include <Windows.h>

namespace py = pybind11;
using ScreenshotTools::Handles::IHandle;
using ScreenshotTools::Handles::MonitorHandle;
using ScreenshotTools::Handles::WindowHandle;
using ScreenshotTools::Utils::WinRTInitializer;

PYBIND11_MODULE(_handles, m) {
    static WinRTInitializer initializer;

    py::class_<POINT>{m, "Point"}
            .def(py::init<>())
            .def_readwrite("x", &POINT::x)
            .def_readwrite("y", &POINT::y);

    py::class_<RECT>{m, "Rectangle"}
            .def(py::init<>())
            .def_readwrite("left", &RECT::left)
            .def_readwrite("top", &RECT::top)
            .def_readwrite("right", &RECT::right)
            .def_readwrite("bottom", &RECT::bottom);

    py::class_<IHandle> baseHandle{m, "BaseHandle"};

    py::class_<MonitorHandle, IHandle>{m, "MonitorHandle"}
            .def(py::init<>())
            .def(py::init<const RECT &>())
            .def(py::init<const POINT &>());

    py::class_<WindowHandle, IHandle>{m, "WindowHandle"}
            .def(py::init<const std::string &>());
}

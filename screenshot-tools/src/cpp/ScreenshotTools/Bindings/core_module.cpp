#include <pybind11/stl.h>

#include "PybindCapture.h"
#include "WinRTInitializer.h"

namespace py = pybind11;
using ScreenshotTools::Handles::IHandle;
using ScreenshotTools::Bindings::PybindCapture;
using ScreenshotTools::Utils::WinRTInitializer;

PYBIND11_MODULE(_core, m) {
    static WinRTInitializer initializer;

    py::class_<PybindCapture>{m, "Capture"}
            .def(py::init<const IHandle &, bool>())
            .def(py::init<const IHandle &>())
            .def(py::init<bool>())
            .def(py::init<>())
            .def("__enter__", &PybindCapture::Enter, py::return_value_policy::reference_internal)
            .def("__iter__", &PybindCapture::Iter, py::return_value_policy::reference_internal)
            .def("__exit__", &PybindCapture::Exit)
            .def("__next__", &PybindCapture::Next);
}

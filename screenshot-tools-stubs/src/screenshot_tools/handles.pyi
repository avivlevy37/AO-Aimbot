from ._handles import BaseHandle, MonitorHandle
from ._handles import Point as _Point
from ._handles import Rectangle as _Rectangle
from ._handles import WindowHandle

__all__ = ["BaseHandle", "MonitorHandle", "Point", "Rectangle", "WindowHandle"]

class Point(_Point):
    x: int
    y: int

    def __init__(  # pylint: disable=super-init-not-called
        self,
        x: int,  # pylint: disable=unused-argument
        y: int,  # pylint: disable=unused-argument
    ) -> None: ...

class Rectangle(_Rectangle):
    top: int
    left: int
    bottom: int
    right: int

    def __init__(  # pylint: disable=super-init-not-called
        self,
        top: int,  # pylint: disable=unused-argument
        left: int,  # pylint: disable=unused-argument
        bottom: int,  # pylint: disable=unused-argument
        right: int,  # pylint: disable=unused-argument
    ) -> None: ...

# pylint: disable=unused-argument,super-init-not-called

from ._handles import BaseHandle, MonitorHandle
from ._handles import Point as _Point
from ._handles import Rectangle as _Rectangle
from ._handles import WindowHandle

__all__ = ["BaseHandle", "MonitorHandle", "Point", "Rectangle", "WindowHandle"]

class Point(_Point):
    x: int
    y: int

    def __init__(self, x: int, y: int) -> None: ...

class Rectangle(_Rectangle):
    top: int
    left: int
    bottom: int
    right: int

    def __init__(
        self,
        top: int,
        left: int,
        bottom: int,
        right: int,
    ) -> None: ...

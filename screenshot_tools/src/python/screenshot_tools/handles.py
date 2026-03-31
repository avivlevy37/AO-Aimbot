from ._handles import BaseHandle, MonitorHandle, WindowHandle
from ._handles import Point as _Point
from ._handles import Rectangle as _Rectangle


class Point(_Point):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.x = x
        self.y = y


class Rectangle(_Rectangle):
    def __init__(self,
                 top: int,
                 left: int,
                 bottom: int,
                 right: int) -> None:
        super().__init__()
        self.top = top
        self.left = left
        self.bottom = bottom
        self.right = right


__all__ = [
    "BaseHandle",
    "MonitorHandle",
    "Point",
    "Rectangle",
    "WindowHandle",
]

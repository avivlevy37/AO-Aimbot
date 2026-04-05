# pylint: disable=duplicate-code
from typing import overload

class Point:
    x: int
    y: int
    def __init__(self) -> None: ...

class Rectangle:
    top: int
    left: int
    bottom: int
    right: int
    def __init__(self) -> None: ...

class BaseHandle: ...

class MonitorHandle(BaseHandle):
    @overload
    def __init__(self) -> None: ...
    @overload
    def __init__(self, point: Point) -> None: ...
    @overload
    def __init__(self, rectangle: Rectangle) -> None: ...

class WindowHandle(BaseHandle):
    def __init__(
        self,
        window_name: str,  # pylint: disable=unused-argument
    ) -> None: ...

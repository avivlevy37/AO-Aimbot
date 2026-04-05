# pylint: disable=duplicate-code
"""
This module defines MonitorHandle and WindowHandle, two derived classes
of BaseHandle.
"""

from typing import overload

class Point:
    """
    Represents a point (x, y) on the screen, where (0, 0) is the
    top-left corner.
    """

    x: int
    y: int

    def __init__(self) -> None:
        """
        Constructs an **uninitialized** Point object.
        """

class Rectangle:
    """
    Represents a rectangle whose opposite vertices are in
    (left, top) and (right, bottom).

    :see: Point
    """

    top: int
    left: int
    bottom: int
    right: int

    def __init__(self) -> None:
        """
        Constructs an **uninitialized** Rectangle object.
        """

class BaseHandle: ...

class MonitorHandle(BaseHandle):
    """
    Can be passed to the Capture class to capture a monitor.
    """

    @overload
    def __init__(self) -> None:
        """
        Get the handle to the primary monitor.
        """

    @overload
    def __init__(self, point: Point) -> None:
        """
        Get the handle to the monitor from point (x, y) on the screen.

        :except RuntimeError: If the monitor was not found.
        """

    @overload
    def __init__(self, rectangle: Rectangle) -> None:
        """
        Get the handle to the monitor the rectangle between
        (left, top) and (right, bottom) is in.

        :except RuntimeError: If the monitor was not found.
        """

class WindowHandle(BaseHandle):
    """
    Can be passed to the Capture class to capture a window.
    """

    def __init__(self, window_name: str) -> None:
        """
        Get the handle to the window whose name is `window_name`.

        :except RuntimeError: If the window was not found.
        """

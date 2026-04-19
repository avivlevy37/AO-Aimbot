"""
This module defines the Capture class.
"""

from types import TracebackType
from typing import Self

from numpy import ndarray

from ._handles import BaseHandle, MonitorHandle, WindowHandle

class Capture:
    """
    A class that serves as a context manager.
    Inside the context, the object can be used as an **endless**
    generator of `numpy.ndarray` frames, captured from the screen.

    Example usage:
    >>> with Capture(WindowHandle('Roblox'), True) as capture:
    >>>    for frame in capture:
    >>>        if not frame:
    >>>            break

    You can also use it in a `while` loop:
    >>> with Capture(MonitorHandle()) as capture:
    >>>     stop = False
    >>>     while not stop:
    >>>         stop = bool(frame)
    """

    def __init__(
        self, handle: BaseHandle | None = None, own_frame: bool = False
    ) -> None:
        """
        Construct the screen/monitor capture object.

        :param handle: Which monitor/window to capture,
                       defaults to the primary monitor.
        :param own_frame: Whether the returned frame object is
                          allocated each time to be owned by the
                          Python object--may reduce performance.
        :return: The captured frame, empty if unsuccessful.
        """

    def __enter__(self) -> Self:
        """
        Begin a capture session for the duration of the context.
        """

    def __iter__(self) -> Self:
        """
        Syntactic sugar so the object can be used in a `for` loop.

        :return: The object itself.
        """

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None:
        """
        End the capture session.
        """

    def __next__(self) -> ndarray | None:
        """
        Retrieve the latest frame captured.

        :raises RuntimeError: If there's no active session.
        :return: The captured frame in BGRA format, or
                 `None` if unsuccessful.
        """

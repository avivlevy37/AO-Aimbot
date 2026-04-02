from types import TracebackType
from typing import Self

from numpy import ndarray

from ._handles import BaseHandle as BaseHandle
from ._handles import MonitorHandle as MonitorHandle
from ._handles import WindowHandle as WindowHandle


class Capture:
    def __init__(self,
                 handle: BaseHandle | None = None,
                 own_frame: bool = False) -> None:
        ...

    def __iter__(self) -> Self: ...
    def __next__(self) -> ndarray | None: ...
    def __enter__(self) -> Self: ...

    def __exit__(self,
                 exception_type: type[BaseException] | None,
                 exception_value: BaseException | None,
                 traceback: TracebackType | None) -> bool | None:
        ...


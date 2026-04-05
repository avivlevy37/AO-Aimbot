from types import TracebackType
from typing import Self

from numpy import ndarray

from ._handles import BaseHandle

class Capture:
    def __init__(
        self,
        handle: BaseHandle | None = None,  # pylint: disable=unused-argument
        own_frame: bool = False,  # pylint: disable=unused-argument
    ) -> None: ...
    def __iter__(self) -> Self: ...
    def __next__(self) -> ndarray | None: ...
    def __enter__(self) -> Self: ...
    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool | None: ...

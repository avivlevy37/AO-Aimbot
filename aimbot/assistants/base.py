from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from cv2.typing import MatLike
from PIL.Image import Image
from pyautogui import Point

_ScreenshotT = TypeVar("_ScreenshotT", bound=Image | MatLike)


class BaseAssistant(ABC, Generic[_ScreenshotT]):
    @abstractmethod
    def assist(
        self,
        screenshot: _ScreenshotT,
        mouse: Point,
    ) -> None:
        pass

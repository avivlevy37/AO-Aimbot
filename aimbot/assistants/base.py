from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from cv2.typing import MatLike
from PIL.Image import Image
from pyautogui import Point

_ScreenshotType = TypeVar("_ScreenshotType", bound=Image | MatLike)


class BaseAssistant(ABC, Generic[_ScreenshotType]):
    @abstractmethod
    def assist(
        self,
        screenshot: _ScreenshotType,
        mouse: Point,
    ) -> None:
        pass

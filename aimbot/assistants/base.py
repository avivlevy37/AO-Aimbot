from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from cv2.typing import MatLike
from PIL.Image import Image
from pyautogui import Point

ScreenshotType = TypeVar("ScreenshotType", bound=Image | MatLike)


class BaseAssistant(ABC, Generic[ScreenshotType]):
    @abstractmethod
    def assist(
        self,
        screenshot: ScreenshotType,
        mouse: Point,
    ) -> None:
        pass

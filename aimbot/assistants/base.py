from abc import ABC, abstractmethod

from cv2.typing import MatLike
from pyautogui import Point

from ..context import Context


class BaseAssistant(ABC):
    @abstractmethod
    def assist(
        self,
        context: Context,
        screenshot: MatLike,
        mouse: Point,
    ) -> None:
        pass

from abc import ABC, abstractmethod

from cv2.typing import MatLike
from pyautogui import Point


class BaseAssistant(ABC):
    @abstractmethod
    def assist(
        self,
        screenshot: MatLike,
        mouse: Point,
    ) -> None:
        pass

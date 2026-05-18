from cv2.typing import MatLike
from PIL.Image import Image
from pyautogui import Point
from pygetwindow import Window
from ultralytics.engine.results import Results
from ultralytics.models import YOLO

from ...conversions import convert_pillow_to_opencv
from ...context import Context
from ...debug import show_model_matches
from ..base import BaseAssistant


class Snapper(BaseAssistant[Image]):
    def __init__(self, context: Context, model: YOLO, window: Window) -> None:
        self.context: Context = context
        self.model: YOLO = model
        self.window: Window = window

    def assist(
        self,
        screenshot: Image,
        mouse: Point,
    ) -> None:
        results: list[Results] = self.model.predict(screenshot, verbose=False)
        if self.context.is_debug:
            cv = convert_pillow_to_opencv(screenshot)
            show_model_matches(self.context, cv, results)

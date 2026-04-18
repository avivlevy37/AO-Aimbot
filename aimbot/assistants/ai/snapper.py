from cv2.typing import MatLike
from pyautogui import Point
from ultralytics.engine.results import Results
from ultralytics.models import YOLO

from ...context import Context
from ...debug import show_model_matches
from ..base import BaseAssistant


class Snapper(BaseAssistant):
    def __init__(self, model: YOLO):
        self.model: YOLO = model

    def assist(
        self,
        context: Context,
        screenshot: MatLike,
        mouse: Point,
    ) -> None:
        results: list[Results] = self.model.predict(screenshot)
        if context.is_debug:
            show_model_matches(context, screenshot, results)

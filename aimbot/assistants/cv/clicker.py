from cv2.typing import MatLike
from pyautogui import Point
from pydirectinput import press

from ...config import Config
from ...crosshair_finder import CrosshairFinder
from ...context import Context
from ...debug import show_template_matches
from ...enums import ECrosshair
from ..base import BaseAssistant


class Clicker(BaseAssistant):
    def __init__(self, config: Config):
        self.finder = CrosshairFinder(config)

    def assist(
        self,
        context: Context,
        screenshot: MatLike,
        mouse: Point,
    ) -> None:
        if context.is_debug:
            identified = self.finder.identify_crosshair(screenshot, mouse)
            show_template_matches(
                context,
                screenshot,
                identified,
            )
            if identified is None:
                return
            crosshair, result = identified
        else:
            crosshair = ECrosshair.AIMED
            possible_result = self.finder.find_crosshair(
                screenshot,
                crosshair,
                mouse,
            )
            if possible_result is None:
                return
            result = possible_result
        if crosshair != ECrosshair.AIMED or result.confidence < 0.94:
            return
        press("q")

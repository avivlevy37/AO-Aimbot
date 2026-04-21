from cv2.typing import MatLike
from pyautogui import Point
from pydirectinput import press

from ...config import Config
from ...context import Context
from ...crosshair_finder import CrosshairFinder
from ...debug import show_template_matches
from ...enums import ECrosshair
from ..base import BaseAssistant


class Clicker(BaseAssistant):
    def __init__(self, config: Config):
        self.finder: CrosshairFinder = CrosshairFinder(config)
        template_config = config.runtime.cv.templating
        self.required_confidence: float = template_config.color_confidence

    def assist(
        self,
        context: Context,
        screenshot: MatLike,
        mouse: Point,
    ) -> None:
        crosshair: ECrosshair
        confidence: float

        if context.is_debug:
            identified = self.finder.identify_crosshair(screenshot, mouse)
            show_template_matches(
                context,
                screenshot,
                identified,
                mouse,
            )
            if identified is None:
                return
            crosshair, confidence = identified
        else:
            crosshair = ECrosshair.AIMED
            result = self.finder.find_crosshair(
                screenshot,
                crosshair,
                mouse,
            )
            if result is None:
                return
            confidence = result

        confident: bool = confidence >= self.required_confidence
        if crosshair != ECrosshair.AIMED or not confident:
            return
        press("q")

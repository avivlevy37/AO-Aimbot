from math import dist
from statistics import mean

import pyautogui as pg
from PIL.Image import Image
from pyautogui import Point
from pygetwindow import Window
from ultralytics.engine.results import Results
from ultralytics.models import YOLO

from ...conversions import convert_pillow_to_opencv
from ...context import Context
from ...debug import show_model_matches
from ...enums import EClass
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

        for result in results:
            if result.boxes is None:
                continue

            humanoids = {
                center: distance
                for (x1, y1, x2, y2), class_id in zip(
                    result.boxes.xyxy.tolist(),
                    result.boxes.cls.tolist(),
                )
                if result.names[int(class_id)] == EClass.HUMANOID
                and (
                    distance := dist(
                        center := (mean([x1, x2]), mean([y1, y2])),
                        mouse,
                    )
                )
                <= self.context.config.runtime.ai.max_auto_snap_distance
            }
            if not humanoids:
                continue
            closest = min(humanoids, key=humanoids.__getitem__)
            x, y = closest

            pg.moveTo(
                self.window.left + x,
                self.window.top + y,
                duration=self.context.config.runtime.ai.snap_drag_duration,
            )
            break

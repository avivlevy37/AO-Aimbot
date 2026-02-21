"""
This module includes some debugging utilities.
"""
import logging
from dataclasses import dataclass
from typing import Iterable

import cv2
from PIL.Image import Image
from ultralytics.engine.results import Results

from .config import Config
from .enums import EClass, EWindowName
from .screenshot import pillow_to_opencv

ESCAPE = 27
STOP_KEYS = {ESCAPE, ord('q')}

DEBUG_WINDOWS = (EWindowName.PROCESSED,)


@dataclass
class ShowModelMatches:
    """
    A dataclass representing the result of show_model_matches().
    """
    should_close: bool


def should_close(key: int, window_names: Iterable[EWindowName]) -> bool:
    """
    Check whether the user has interacted with OpenCV's debugging
    windows in a way that indicates that the program should be
    terminated.
    :param key: The key returned by cv2.waitKey().
    :param window_names: A subset of the registered windows that
                         should be tested for having been closed.
    :return: Whether the user has indicated that they would like to
             close the program.
    """
    return key & 0xff in STOP_KEYS or any(
        cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1
        for window in window_names
    )


def show_model_matches(pil_screenshot: Image,
                       results: list[Results] | None,
                       config: Config) -> ShowModelMatches:
    """
    Shows rectangles around humanoid matches

    :param pil_screenshot: _description_
    :param results: _description_
    :param config: _description_
    :return: _description_
    """
    if results is None:
        return ShowModelMatches(False)
    cv_screenshot = pillow_to_opencv(pil_screenshot)
    for det in results:
        if det.boxes is None:
            continue
        labels = det.names

        for box, cls in zip(det.boxes.xyxy, det.boxes.cls):
            if labels[int(cls)] != EClass.HUMANOID:
                continue
            xyxy = tuple(int(coordinate) for coordinate in box)
            x1, y1, x2, y2 = xyxy
            logging.debug('Found person: (%d, %d)-(%d, %d)', *xyxy)

            cv_screenshot = cv2.rectangle(
                cv_screenshot,
                (x1, y1),
                (x2, y2),
                (0, 0, 255),
            )
    cv2.imshow(EWindowName.PROCESSED, cv_screenshot)
    key = cv2.waitKey(config.debug.wait_key_milliseconds)
    return ShowModelMatches(
        should_close=should_close(key, DEBUG_WINDOWS),
    )

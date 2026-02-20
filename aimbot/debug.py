"""
This module includes some debugging utilities.
"""
from typing import Iterable

import cv2

from .enums import EWindowName

ESCAPE = 27
STOP_KEYS = {ESCAPE, ord('q')}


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

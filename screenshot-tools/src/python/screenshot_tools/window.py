import logging

from pyautogui import Point
from pygetwindow import Window, getWindowsWithTitle


def is_on_window(point: Point, window_name: str) -> bool:
    windows: list[Window] = getWindowsWithTitle(window_name)
    if not windows:
        logging.warning(
            "No window with title %s found!",
            repr(str(window_name)),
        )
        return False
    window, *_ = windows
    return (
        window.left <= point.x <= window.right
        and window.top <= point.y <= window.bottom
    )

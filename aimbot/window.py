import logging

from pyautogui import Point
from pygetwindow import Window, getWindowsWithTitle


def get_window(window_name: str, verbose: bool = False) -> Window | None:
    windows: list[Window] = getWindowsWithTitle(window_name)
    if not windows:
        if verbose:
            logging.warning(
                "No window with title %s found!",
                repr(str(window_name)),
            )
        return None
    window, *_ = windows
    return window


def is_on_window(point: Point, window: Window) -> bool:
    result: bool = (
        window.left <= point.x <= window.right
        and window.top <= point.y <= window.bottom
        and window.isActive
    )
    return result


def rel_to_window(point: Point, window: Window) -> Point | None:
    if window is None or not is_on_window(point, window):
        return None
    x, y = point
    return Point(x - window.left, y - window.top)
